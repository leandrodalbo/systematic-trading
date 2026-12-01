import pandas as pd

from data_analysis.core.constants import PERCENT
from data_analysis.indicators.trend import vs_average


def z_score(closes: pd.Series, window: int) -> pd.Series:
    rolling = closes.rolling(window)
    return (closes - rolling.mean()) / rolling.std()


def detrended_price_oscillator(closes: pd.Series, window: int) -> pd.Series:
    """% distance of each close from its `window`-day average, with no shift (Bandy's detrending)."""
    return vs_average(closes, window)


def position_in_range(values: pd.Series, window: int) -> pd.Series:
    """Where each value sits in its last `window` values: 0 = lowest, 100 = highest.
    NaN when not ready, when a value is missing, or when the window is flat (no range)."""
    rolling = values.rolling(window)
    lowest = rolling.min()
    return (values - lowest) / (rolling.max() - lowest) * PERCENT
