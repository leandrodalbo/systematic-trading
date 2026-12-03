from data_analysis.rules.entries import PirDpoBelow
from data_analysis.rules.exits import PirDpoAbove
from data_analysis.systems.pir_dpo import pir_dpo_system
from data_analysis.systems.system import System


def test_rules():
    system = pir_dpo_system(ma_window=2, pir_window=3, buy_below=10, sell_above=50)

    assert system == System(
        name="pir-dpo-system",
        entry_rules=(PirDpoBelow(level=10, ma_window=2, pir_window=3),),
        exit_rules=(PirDpoAbove(level=50, ma_window=2, pir_window=3),),
    )


def test_defaults(closing_at):
    days = closing_at([100 + (day * 7) % 11 for day in range(60)])

    system = pir_dpo_system()

    assert system == pir_dpo_system(ma_window=20, pir_window=20, buy_below=25, sell_above=75)
    assert system.entry_signals(days).sum() == 6
