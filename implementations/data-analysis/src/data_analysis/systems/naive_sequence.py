from data_analysis.core.constants import NAIVE_SEQUENCE_SYSTEM
from data_analysis.domain.market import MarketDirection
from data_analysis.rules.entries import ConsecutiveDays
from data_analysis.rules.exits import HoldingDays, ProfitTarget, StopLoss
from data_analysis.systems.system import System


def naive_sequence_system(
    days_in_a_row: int,
    direction: MarketDirection,
    stop_percent: float,
    target_percent: float,
    holding_days: int,
) -> System:
    return System(
        name=NAIVE_SEQUENCE_SYSTEM,
        entry_rules=(ConsecutiveDays(days_in_a_row, direction),),
        exit_rules=(StopLoss(stop_percent), ProfitTarget(target_percent), HoldingDays(holding_days)),
    )
