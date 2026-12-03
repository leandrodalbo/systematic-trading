from dataclasses import dataclass
from enum import Enum
from typing import Self

import pandas as pd

from data_analysis.core.constants import PERCENT


class ExitReason(Enum):
    """In order of priority: when two exits fall on the same day, the first one here wins."""
    STOP = "stop"
    TARGET = "target"
    HOLDING_DAYS = "holding_days"
    EXIT_SIGNAL = "exit_signal"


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
    def at_close(cls, date: pd.Timestamp, close: float, reason: ExitReason) -> Self:
        """Sells at the bar's close."""
        return cls(date=date, price=close, reason=reason)


@dataclass(frozen=True)
class OpenTrade:
    ticker: str
    entry_date: pd.Timestamp
    entry_price: float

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
