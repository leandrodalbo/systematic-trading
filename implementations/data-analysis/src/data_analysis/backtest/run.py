from dataclasses import dataclass

import pandas as pd

from data_analysis.domain.market import Bar
from data_analysis.domain.trade import ClosedTrade, Exit, OpenTrade
from data_analysis.systems.system import System


@dataclass(frozen=True)
class _Holding:
    """`exit` is the trade's first exit, known from the bars; `None` when no bar hits a rule."""
    trade: OpenTrade
    exit: Exit | None
    quantity: float
    entry_number: int


def run_backtest(
    bars: pd.DataFrame,
    system: System,
    ticker: str,
    start: pd.Timestamp,
    end: pd.Timestamp,
    initial_equity: float,
    trade_size: float,
) -> tuple[list[ClosedTrade], pd.Series]:
    """Walks the bars from `start` to `end`, one trade at most: each bar checks the exit first, then the entry.

    The rules get every bar, so indicators are ready on `start`.

    Returns the closed trades and the equity at each close. A trade still open on `end` stays open:
    it is not in the trades, but the equity counts it at the last close.
    """
    trades: list[ClosedTrade] = []
    holding: _Holding | None = None
    equity: dict[pd.Timestamp, float] = {}
    entries = system.entry_signals(bars)
    window = bars.loc[start:end]
    for number, (date, bar) in enumerate(zip(pd.DatetimeIndex(window.index), Bar.all_from(window))):
        sold = _sold_on(date, holding, number)
        if sold is not None:
            trades.append(sold)
            holding = None
        if holding is None and entries.at[date]:
            opened = OpenTrade(ticker=ticker, entry_date=date, entry_price=bar.close)
            holding = _buy(opened, system, bars, trade_size, number)
        equity[date] = initial_equity + sum(trade.profit for trade in trades) + _open_profit(holding, bar)
    return trades, pd.Series(equity)


def _buy(trade: OpenTrade, system: System, bars: pd.DataFrame, trade_size: float, number: int) -> _Holding:
    """Buys `trade_size` worth at the entry price, on bar `number`."""
    return _Holding(
        trade=trade,
        exit=system.first_exit(trade, bars),
        quantity=trade_size / trade.entry_price,
        entry_number=number,
    )


def _sold_on(date: pd.Timestamp, holding: _Holding | None, number: int) -> ClosedTrade | None:
    """The closed trade when the exit falls on `date` (bar `number`); `None` when nothing is sold."""
    if holding is None or holding.exit is None or holding.exit.date != date:
        return None
    return ClosedTrade(
        open_trade=holding.trade,
        exit=holding.exit,
        quantity=holding.quantity,
        days_held=number - holding.entry_number,
    )


def _open_profit(holding: _Holding | None, bar: Bar) -> float:
    """The open trade marked at this bar's close; 0 when nothing is held."""
    if holding is None:
        return 0
    return holding.trade.profit_at(bar.close, holding.quantity)
