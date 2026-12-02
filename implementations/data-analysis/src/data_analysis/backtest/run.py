from dataclasses import dataclass

import pandas as pd

from data_analysis.domain.market import Bar
from data_analysis.domain.trade import ClosedTrade, Exit, OpenTrade, SystemTradeSetup


@dataclass(frozen=True)
class _Holding:
    trade: OpenTrade
    quantity: float
    entry_number: int

    def days_held(self, number: int) -> int:
        """Bars since the entry bar (day 0), at bar `number`."""
        return number - self.entry_number

def run_backtest(
    bars: pd.DataFrame,
    entries: pd.Series,
    setup: SystemTradeSetup,
    ticker: str,
    start: pd.Timestamp,
    end: pd.Timestamp,
    initial_equity: float,
    trade_size: float,
    exits: pd.Series | None = None,
) -> tuple[list[ClosedTrade], pd.Series]:
    """Walks the bars from `start` to `end`, one trade at most: each bar checks the exit first, then the entry.

    `exits` is shaped like `entries`; `None` means no signal exits.

    Returns the closed trades and the equity at each close. A trade still open on `end` stays open:
    it is not in the trades, but the equity counts it at the last close.
    """
    trades: list[ClosedTrade] = []
    holding: _Holding | None = None
    equity: dict[pd.Timestamp, float] = {}
    window = bars.loc[start:end]
    for number, (date, bar) in enumerate(zip(pd.DatetimeIndex(window.index), Bar.all_from(window))):
        if holding is not None:
            holding = _should_sell(holding, date, bar, number, _exit_signal(exits, date), trades)
        if holding is None:
            holding = _buy_on_entry(bool(entries.at[date]), ticker, date, bar, number, setup, trade_size)
        equity[date] = initial_equity + sum(trade.profit for trade in trades) + _open_profit(holding, bar)
    return trades, pd.Series(equity)


def _exit_signal(exits: pd.Series | None, date: pd.Timestamp) -> bool:
    """The sell signal on `date`; always `False` when the system gives no `exits`."""
    if exits is None:
        return False
    return bool(exits.at[date])


def _should_sell(
    holding: _Holding, date: pd.Timestamp, bar: Bar, number: int, exit_signal: bool, trades: list[ClosedTrade]
) -> _Holding | None:
    """While holding: when the bar hits an exit, adds the closed trade to `trades` and returns `None`
    (nothing held); otherwise keeps holding."""
    sold = holding.trade.exit_on(date, bar, days_held=holding.days_held(number), exit_signal=exit_signal)
    if sold is not None:
        trades.append(_closed(holding, sold, number))
        return None
    else:
        return holding
    
def _buy_on_entry(
    entry: bool,
    ticker: str,
    date: pd.Timestamp,
    bar: Bar,
    number: int,
    setup: SystemTradeSetup,
    trade_size: float,
) -> _Holding | None:
    """While not holding: on an entry day, buys `trade_size` worth at the close; otherwise stays out (`None`)."""
    if entry == True:
        trade = OpenTrade.from_entry(ticker, date, bar.close, setup)
        return _Holding(trade=trade, quantity=trade_size / bar.close, entry_number=number)
    else:    
        return None
    

def _closed(holding: _Holding, sold: Exit, number: int) -> ClosedTrade:
    return ClosedTrade(
        open_trade=holding.trade,
        exit=sold,
        quantity=holding.quantity,
        days_held=holding.days_held(number),
    )


def _open_profit(holding: _Holding | None, bar: Bar) -> float:
    """The open trade marked at this bar's close; 0 when nothing is held."""
    if holding is None:
        return 0
    return holding.trade.profit_at(bar.close, holding.quantity)
