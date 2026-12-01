from dataclasses import dataclass
from enum import Enum
from typing import Self

import pandas as pd

from data_analysis.core.constants import PERCENT
from data_analysis.domain.market import BarColumn


@dataclass(frozen=True)
class SystemTradeSetup:
    """Each exit rule is optional: `None` means off, so the trade never exits for that reason."""
    system: str
    stop_percent: float | None = None
    target_percent: float | None = None
    holding_days: int | None = None


class ExitReason(Enum):
    STOP = "stop"
    TARGET = "target"
    HOLDING_DAYS = "holding_days"


@dataclass(frozen=True)
class Exit:
    date: pd.Timestamp
    price: float
    reason: ExitReason

    @classmethod
    def at_stop(cls, date: pd.Timestamp, open_price: float, stop_price: float) -> Self:
        """The stop is a market order: on a gap down it fills at the open, below the stop."""
        return cls(date=date, price=min(open_price, stop_price), reason=ExitReason.STOP)

    @classmethod
    def at_target(cls, date: pd.Timestamp, target_price: float) -> Self:
        """The target fills at its own price, even on a gap up."""
        return cls(date=date, price=target_price, reason=ExitReason.TARGET)

    @classmethod
    def at_close(cls, date: pd.Timestamp, close: float) -> Self:
        """Holding days reached: the trade sells at the bar's close."""
        return cls(date=date, price=close, reason=ExitReason.HOLDING_DAYS)


@dataclass(frozen=True)
class OpenTrade:
    ticker: str
    entry_date: pd.Timestamp
    entry_price: float
    stop_price: float | None
    target_price: float | None
    setup: SystemTradeSetup

    @classmethod
    def from_entry(cls, ticker: str, entry_date: pd.Timestamp, entry_close: float, setup: SystemTradeSetup) -> Self:
        """The trade opens at the entry bar's close; its stop and target are set from that close."""
        return cls(
            ticker=ticker,
            entry_date=entry_date,
            entry_price=entry_close,
            stop_price=_stop_price(entry_close, setup.stop_percent),
            target_price=_target_price(entry_close, setup.target_percent),
            setup=setup,
        )

    def exit_on(self, date: pd.Timestamp, bar: pd.Series, days_held: int) -> Exit | None:
        """The exit for this bar at its fill price; `None` means nothing was hit, keep the trade.
        The stop wins, then the target, then holding days; a rule that is off never exits.
        The stop is checked on the low and the target on the high, since both can be hit during the day.
        `days_held` counts bars since the entry bar, which is day 0."""
        if self.stop_price is not None and bar.at[BarColumn.LOW] <= self.stop_price:
            return Exit.at_stop(date, bar.at[BarColumn.OPEN], self.stop_price)
        if self.target_price is not None and bar.at[BarColumn.HIGH] >= self.target_price:
            return Exit.at_target(date, self.target_price)
        if self.setup.holding_days is not None and days_held >= self.setup.holding_days:
            return Exit.at_close(date, bar.at[BarColumn.CLOSE])
        return None

    def profit_at(self, price: float, quantity: float) -> float:
        """What the trade makes (or loses, when negative) if it is sold at `price`."""
        return (price - self.entry_price) * quantity


@dataclass(frozen=True)
class ClosedTrade:
    open_trade: OpenTrade
    exit: Exit
    quantity: float
    days_held: int

    @property
    def profit(self) -> float:
        return self.open_trade.profit_at(self.exit.price, self.quantity)

    @property
    def profit_percent(self) -> float:
        """The profit as a % of what the quantity cost at the entry."""
        return self.profit / (self.open_trade.entry_price * self.quantity) * PERCENT


def _stop_price(entry_close: float, stop_percent: float | None) -> float | None:
    """A `stop_percent` of 2 puts the stop 2% below the entry close; `None` when the stop is off."""
    if stop_percent is None:
        return None
    return entry_close * (1 - stop_percent / PERCENT)


def _target_price(entry_close: float, target_percent: float | None) -> float | None:
    """A `target_percent` of 5 puts the target 5% above the entry close; `None` when the target is off."""
    if target_percent is None:
        return None
    return entry_close * (1 + target_percent / PERCENT)
