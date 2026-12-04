import pandas as pd

from data_analysis.core.constants import PERCENT
from data_analysis.domain.market import BarColumn


def average_true_range_percent(bars: pd.DataFrame, window: int) -> pd.Series:
    """ATR as a % of the close (simple average, no smoothing)."""
    return _true_range(bars).rolling(window).mean() / bars[BarColumn.CLOSE] * PERCENT


def percent_rank(values: pd.Series, window: int) -> pd.Series:
    """% of the other values in the last `window` that are lower: 0 = none, 100 = all. NaN when not ready."""
    lower_count = values.rolling(window).rank(method="min") - 1
    return lower_count / (window - 1) * PERCENT


def _true_range(bars: pd.DataFrame) -> pd.Series:
    """The biggest of the day's range and the moves from the last close. The first bar only has its range."""
    high, low = bars[BarColumn.HIGH], bars[BarColumn.LOW]
    last_close = bars[BarColumn.CLOSE].shift()
    distances = [high - low, (high - last_close).abs(), (low - last_close).abs()]
    return pd.concat(distances, axis=1).max(axis=1)
