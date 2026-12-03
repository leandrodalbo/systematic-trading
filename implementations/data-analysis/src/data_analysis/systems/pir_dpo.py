from data_analysis.core.constants import (
    PIR_DPO_SYSTEM,
    PIR_DPO_SYSTEM_BUY_BELOW,
    PIR_DPO_SYSTEM_MA_WINDOW,
    PIR_DPO_SYSTEM_PIR_WINDOW,
    PIR_DPO_SYSTEM_SELL_ABOVE,
)
from data_analysis.rules.entries import PirDpoBelow
from data_analysis.rules.exits import PirDpoAbove
from data_analysis.systems.system import System


def pir_dpo_system(
    ma_window: int = PIR_DPO_SYSTEM_MA_WINDOW,
    pir_window: int = PIR_DPO_SYSTEM_PIR_WINDOW,
    buy_below: float = PIR_DPO_SYSTEM_BUY_BELOW,
    sell_above: float = PIR_DPO_SYSTEM_SELL_ABOVE,
) -> System:
    return System(
        name=PIR_DPO_SYSTEM,
        entry_rules=(PirDpoBelow(buy_below, ma_window, pir_window),),
        exit_rules=(PirDpoAbove(sell_above, ma_window, pir_window),),
    )
