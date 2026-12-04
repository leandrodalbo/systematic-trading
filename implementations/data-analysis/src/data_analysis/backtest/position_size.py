from random import Random

import pandas as pd

from data_analysis.core.constants import (
    CAR25_QUANTILE,
    LOWEST_PERCENT,
    PERCENT,
    POSITION_SIZE_SEED,
    POSITION_SIZE_SEQUENCES,
    POSITION_SIZE_STEP_PERCENT,
    POSITION_SIZE_YEARS_AHEAD,
)
from data_analysis.core.errors import RiskToleranceError
from data_analysis.domain.equity import (
    drawdown_percent,
    yearly_growth_percent,
    years_covered,
)
from data_analysis.domain.market import BarColumn
from data_analysis.domain.position_size import PositionSize
from data_analysis.domain.trade import ClosedTrade


def find_position_size(
    trades: list[ClosedTrade],
    bars: pd.DataFrame,
    drawdown_limit: float,
    certainty: float,
) -> PositionSize:
    """The biggest size that keeps the drawdown within `drawdown_limit` % in `certainty` % of random futures.

    `bars` cover only the backtest's dates: they set how often the system trades.
    """
    _ensure_risk_tolerance_in_range(drawdown_limit, certainty)
    if not trades:
        return PositionSize(account_percent=None, car25_percent=None)
    returns = _daily_returns(trades, bars)
    sequences = _draw_sequences(len(trades), _trades_ahead(len(trades), bars))
    for account_percent in range(PERCENT, 0, -POSITION_SIZE_STEP_PERCENT):
        equity = _equity(returns, sequences, account_percent)
        if _likely_drawdown_percent(equity, certainty) <= drawdown_limit:
            return PositionSize(account_percent=account_percent, car25_percent=_car25_percent(equity))
    return PositionSize(account_percent=0, car25_percent=0)


def _ensure_risk_tolerance_in_range(drawdown_limit: float, certainty: float) -> None:
    if not all(LOWEST_PERCENT <= percent <= PERCENT for percent in (drawdown_limit, certainty)):
        raise RiskToleranceError()


def _daily_returns(trades: list[ClosedTrade], bars: pd.DataFrame) -> pd.DataFrame:
    """One row per trade: its return since the entry at each close, then at the exit price until the row ends."""
    return pd.DataFrame([_trade_returns(trade, bars) for trade in trades]).ffill(axis="columns")


def _trade_returns(trade: ClosedTrade, bars: pd.DataFrame) -> list[float]:
    """The exit day counts at the exit price, not at its close."""
    entry = trade.open_trade
    closes = bars.loc[entry.entry_date:trade.exit.date, BarColumn.CLOSE].iloc[:-1]
    return [price / entry.entry_price - 1 for price in (*closes, trade.exit.price)]


def _trades_ahead(trade_count: int, bars: pd.DataFrame) -> int:
    """How many trades the years ahead bring at the backtest's pace, at least one."""
    return max(1, round(trade_count / years_covered(bars) * POSITION_SIZE_YEARS_AHEAD))


def _draw_sequences(trade_count: int, length: int) -> list[list[int]]:
    """Random trade numbers, repeats allowed. The same on every run."""
    random = Random(POSITION_SIZE_SEED)
    return [random.choices(range(trade_count), k=length) for _ in range(POSITION_SIZE_SEQUENCES)]


def _equity(returns: pd.DataFrame, sequences: list[list[int]], account_percent: float) -> pd.DataFrame:
    """The account at each close, starting at 1: one column per sequence."""
    # One value per sequence, trade and day.
    growth = 1 + returns.to_numpy()[sequences] * account_percent / PERCENT
    trade_growth = growth[:, :, -1:]
    before_trade = trade_growth.cumprod(axis=1) / trade_growth
    return pd.DataFrame((before_trade * growth).reshape(len(sequences), -1).T)


def _likely_drawdown_percent(equity: pd.DataFrame, certainty: float) -> float:
    """The max drawdown that `certainty` % of the sequences don't go over."""
    return float(drawdown_percent(equity).max().quantile(certainty / PERCENT))


def _car25_percent(equity: pd.DataFrame) -> float:
    """The yearly growth that 75% of the sequences beat."""
    growth = float(equity.iloc[-1].quantile(CAR25_QUANTILE))
    return yearly_growth_percent(growth, POSITION_SIZE_YEARS_AHEAD)
