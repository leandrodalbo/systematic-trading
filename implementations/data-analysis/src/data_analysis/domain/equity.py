import pandas as pd

from data_analysis.core.constants import DAYS_PER_YEAR, PERCENT


def ending_capital(equity: pd.Series) -> float:
    """The equity at the last close."""
    return equity.iloc[-1]


def net_profit(equity: pd.Series, initial_equity: float) -> float:
    return ending_capital(equity) - initial_equity


def return_percent(equity: pd.Series, initial_equity: float) -> pd.Series:
    """Each day's growth of the account since the start, as a %."""
    return (equity - initial_equity) / initial_equity * PERCENT


def net_profit_percent(equity: pd.Series, initial_equity: float) -> float:
    """The growth on the last day."""
    return return_percent(equity, initial_equity).iloc[-1]


def annual_return_percent(equity: pd.Series, initial_equity: float) -> float:
    """CAR: the yearly growth that turns the initial equity into the ending one, over calendar days."""
    return yearly_growth_percent(ending_capital(equity) / initial_equity, years_covered(equity))


def yearly_growth_percent(growth: float, years: float) -> float:
    """The yearly % that adds up to `growth`: 1.21 times the money in 2 years is 10."""
    return (growth ** (1 / years) - 1) * PERCENT


def years_covered(days: pd.Series | pd.DataFrame) -> float:
    """Calendar years from the first date to the last."""
    return (days.index[-1] - days.index[0]).days / DAYS_PER_YEAR


def drawdown_percent[Equity: (pd.Series, pd.DataFrame)](equity: Equity) -> Equity:
    """Each day's fall from the highest equity so far, as a positive %; 0 on a new high.

    A table has one account per column.
    """
    peaks = equity.cummax()
    one_percent = peaks / PERCENT
    return (peaks - equity) / one_percent


def max_drawdown_percent(equity: pd.Series) -> float:
    """MDD: the largest fall from a peak, as a positive %. Falls inside a trade count."""
    return drawdown_percent(equity).max()
