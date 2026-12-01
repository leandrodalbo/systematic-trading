import pandas as pd

from data_analysis.indicators.trend import vs_average


def z_score(closes: pd.Series, window: int) -> pd.Series:
    rolling = closes.rolling(window)
    return (closes - rolling.mean()) / rolling.std()


def detrended_price_oscillator(closes: pd.Series, window: int) -> pd.Series:
    """% distance of each close from its `window`-day average, with no shift (Bandy's detrending)."""
    return vs_average(closes, window)
