import math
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
    relative_strength_index,
    z_score,
)
from data_analysis.indicators.trend import vs_average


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
        return _first_stop(pd.Series(stop_price, index=bars.index), trade, bars)


@dataclass(frozen=True)
class TrailingStop(ExitRule):
    """A stop that starts `start_percent` below the entry price and gets closer as the price rises."""
    start_percent: float

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        return _first_stop(self._stop_prices(trade, bars), trade, bars)

    def _stop_prices(self, trade: OpenTrade, bars: pd.DataFrame) -> pd.Series:
        """Each day's stop, from the highest price between the entry and the day before."""
        highs = bars[BarColumn.HIGH].where(bars.index > trade.entry_date)
        highest = highs.cummax().shift().fillna(trade.entry_price).clip(lower=trade.entry_price)
        gain_percent = (highest / trade.entry_price - 1) * PERCENT
        return highest * (1 - self._gap_percent(gain_percent) / PERCENT)

    def _gap_percent(self, gain_percent: pd.Series) -> pd.Series:
        """How far the stop is below the highest price: `start_percent` at first, then closer, never 0."""
        return self.start_percent / (1 + (gain_percent / self.start_percent).map(math.log1p))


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


@dataclass(frozen=True)
class CloseAboveAverage(ExitRule):
    """Sells at the close when it is above its `window`-day average."""
    window: int

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        above = vs_average(bars[BarColumn.CLOSE], self.window) > 0
        return _first_close(above, trade, bars, ExitReason.EXIT_SIGNAL)


@dataclass(frozen=True)
class RsiReaches(ExitRule):
    """Sells at the close when RSI is at `level` or higher."""
    level: float
    window: int

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        reached = relative_strength_index(bars[BarColumn.CLOSE], self.window) >= self.level
        return _first_close(reached, trade, bars, ExitReason.EXIT_SIGNAL)


@dataclass(frozen=True)
class ZScoreReaches(ExitRule):
    """Sells at the close when the z-score is at `level` or higher."""
    level: float
    window: int

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        reached = z_score(bars[BarColumn.CLOSE], self.window) >= self.level
        return _first_close(reached, trade, bars, ExitReason.EXIT_SIGNAL)


def _first_stop(stop_prices: pd.Series, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
    """Sells on the first day after the entry bar whose low reaches that day's stop."""
    day = _first_day(bars[BarColumn.LOW] <= stop_prices, trade)
    if day is None:
        return None
    return Exit.at_stop(day, bars[BarColumn.OPEN].loc[day], stop_prices.loc[day])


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
