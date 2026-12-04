import pytest

from data_analysis.backtest.run import run_backtest
from data_analysis.rules.exits import HoldingDays, ProfitTarget, StopLoss
from data_analysis.systems.system import System

_EXIT_RULES = (StopLoss(percent=2), ProfitTarget(percent=5), HoldingDays(days=7))


@pytest.fixture
def backtest(buy_on):
    """Runs SPY with 100,000 initial equity and 10,000 per trade; start and end default to the first and last bar.
    Without `exit_rules` the system has a 2% stop, a 5% target and 7 holding days."""
    def run(bars, entries, start=None, end=None, exit_rules=_EXIT_RULES):
        return run_backtest(
            bars=bars,
            system=System(name="test-system", entry_rules=(buy_on(entries),), exit_rules=exit_rules),
            ticker="SPY",
            start=start if start is not None else bars.index[0],
            end=end if end is not None else bars.index[-1],
            initial_equity=100_000,
            trade_size=10_000,
        )
    return run


@pytest.fixture
def bars_over(closing_at):
    """Builds daily bars over `years`: the first `closes`, then the last of them until the end."""
    def build(years, closes):
        days = years * 365 + 1
        return closing_at(closes + closes[-1:] * (days - len(closes)))
    return build
