from data_analysis.domain.market import MarketDirection
from data_analysis.rules.entries import ConsecutiveDays
from data_analysis.rules.exits import HoldingDays, ProfitTarget, StopLoss
from data_analysis.systems.naive_sequence import naive_sequence_system
from data_analysis.systems.system import System


def test_rules():
    system = naive_sequence_system(
        days_in_a_row=3, direction=MarketDirection.BEARISH, stop_percent=1, target_percent=2, holding_days=7
    )

    assert system == System(
        name="naive-sequence-system",
        entry_rules=(ConsecutiveDays(days=3, direction=MarketDirection.BEARISH),),
        exit_rules=(StopLoss(percent=1), ProfitTarget(percent=2), HoldingDays(days=7)),
    )
