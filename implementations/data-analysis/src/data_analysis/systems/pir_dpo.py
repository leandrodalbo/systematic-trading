import pandas as pd

from data_analysis.core.constants import (
    PIR_DPO_SYSTEM_BUY_BELOW,
    PIR_DPO_SYSTEM_MA_WINDOW,
    PIR_DPO_SYSTEM_PIR_WINDOW,
    PIR_DPO_SYSTEM_SELL_ABOVE,
)
from data_analysis.indicators.mean_reversion import (
    detrended_price_oscillator,
    position_in_range,
)


def pir_dpo_signals(
    closes: pd.Series,
    ma_window: int = PIR_DPO_SYSTEM_MA_WINDOW,
    pir_window: int = PIR_DPO_SYSTEM_PIR_WINDOW,
    buy_below: float = PIR_DPO_SYSTEM_BUY_BELOW,
    sell_above: float = PIR_DPO_SYSTEM_SELL_ABOVE,
) -> tuple[pd.Series, pd.Series]:
    """Entries and exits: PIRDPO below `buy_below`, above `sell_above`. NaN gives False."""
    pir_dpo = position_in_range(detrended_price_oscillator(closes, ma_window), pir_window)
    return pir_dpo < buy_below, pir_dpo > sell_above
