from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from data_analysis.core.constants import PERCENT
from data_analysis.domain.market import BarColumn
from data_analysis.domain.trade import Exit, ExitReason, OpenTrade
from data_analysis.indicators.mean_reversion import (
    detrended_price_oscillator,
    position_in_range,
)


class ExitRule(Protocol):
    @abstractmethod
    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        """The first exit after the entry bar; `None` when no bar hits the rule."""


@dataclass(frozen=True)
class StopLoss(ExitRule):
    """Sells when the low reaches `percent` below the entry price."""
    percent: float

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        stop_price = trade.entry_price * (1 - self.percent / PERCENT)
        day = _first_day(bars[BarColumn.LOW] <= stop_price, trade)
        if day is None:
            return None
        return Exit.at_stop(day, bars[BarColumn.OPEN].loc[day], stop_price)


@dataclass(frozen=True)
class ProfitTarget(ExitRule):
    """Sells when the high reaches `percent` above the entry price."""
    percent: float

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        target_price = trade.entry_price * (1 + self.percent / PERCENT)
        day = _first_day(bars[BarColumn.HIGH] >= target_price, trade)
        if day is None:
            return None
        return Exit.at_target(day, target_price)


@dataclass(frozen=True)
class HoldingDays(ExitRule):
    """Sells at the close, `days` bars after the entry bar."""
    days: int

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        days_held = (bars.index > trade.entry_date).cumsum()
        held_long_enough = pd.Series(days_held >= self.days, index=bars.index)
        return _first_close(held_long_enough, trade, bars, ExitReason.HOLDING_DAYS)


@dataclass(frozen=True)
class PirDpoAbove(ExitRule):
    """Sells at the close when PIRDPO is above `level`."""
    level: float
    ma_window: int
    pir_window: int

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        dpo = detrended_price_oscillator(bars[BarColumn.CLOSE], self.ma_window)
        above = position_in_range(dpo, self.pir_window) > self.level
        return _first_close(above, trade, bars, ExitReason.EXIT_SIGNAL)


def _first_close(hits: pd.Series, trade: OpenTrade, bars: pd.DataFrame, reason: ExitReason) -> Exit | None:
    """Sells at the close of the first hit after the entry bar."""
    day = _first_day(hits, trade)
    if day is None:
        return None
    return Exit.at_close(day, bars[BarColumn.CLOSE].loc[day], reason)


def _first_day(hits: pd.Series, trade: OpenTrade) -> pd.Timestamp | None:
    """The first True day after the entry bar."""
    days = hits.index[hits & (hits.index > trade.entry_date)]
    return next(iter(days), None)
