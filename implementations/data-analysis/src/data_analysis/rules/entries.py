from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from data_analysis.core.constants import (
    ATR_RANK_WINDOW,
    ATR_WINDOW,
    LONG_AVERAGE_WINDOW,
)
from data_analysis.domain.market import BarColumn, MarketDirection
from data_analysis.indicators.mean_reversion import (
    detrended_price_oscillator,
    position_in_range,
)
from data_analysis.indicators.trend import vs_average
from data_analysis.indicators.volatility import average_true_range_percent, percent_rank


class EntryRule(Protocol):
    @abstractmethod
    def signals(self, bars: pd.DataFrame) -> pd.Series:
        """True on the days to buy, one value per bar."""


@dataclass(frozen=True)
class ConsecutiveDays(EntryRule):
    """Buys when the last `days` closes all moved in `direction`. A flat day breaks the run."""
    days: int
    direction: MarketDirection

    def signals(self, bars: pd.DataFrame) -> pd.Series:
        moved = _moved(bars[BarColumn.CLOSE].diff(), self.direction)
        return moved.rolling(self.days).sum() == self.days


@dataclass(frozen=True)
class PirDpoBelow(EntryRule):
    """Buys while PIRDPO is below `level`. NaN gives False."""
    level: float
    ma_window: int
    pir_window: int

    def signals(self, bars: pd.DataFrame) -> pd.Series:
        dpo = detrended_price_oscillator(bars[BarColumn.CLOSE], self.ma_window)
        return position_in_range(dpo, self.pir_window) < self.level


@dataclass(frozen=True)
class AtrRankReaches(EntryRule):
    """Buys while the ATR's percent rank is at `level` or higher. NaN gives False."""
    level: float
    atr_window: int = ATR_WINDOW
    rank_window: int = ATR_RANK_WINDOW

    def signals(self, bars: pd.DataFrame) -> pd.Series:
        atr = average_true_range_percent(bars, self.atr_window)
        return percent_rank(atr, self.rank_window) >= self.level


@dataclass(frozen=True)
class PriceAboveAverage(EntryRule):
    """Buys while the close is above its `window`-day average. NaN gives False."""
    window: int = LONG_AVERAGE_WINDOW

    def signals(self, bars: pd.DataFrame) -> pd.Series:
        return vs_average(bars[BarColumn.CLOSE], self.window) > 0


def _moved(changes: pd.Series, direction: MarketDirection) -> pd.Series:
    match direction:
        case MarketDirection.BULLISH:
            return changes > 0
        case MarketDirection.BEARISH:
            return changes < 0
