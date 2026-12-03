from dataclasses import replace

import pytest

from data_analysis.core.errors import SystemWithoutRulesError
from data_analysis.domain.trade import Exit, ExitReason
from data_analysis.rules.exits import HoldingDays, PirDpoAbove, ProfitTarget, StopLoss
from data_analysis.systems.system import Combine, System


def test_any_of(buy_on, closing_at):
    system = System(
        name="two-entries",
        entry_rules=(buy_on([True, True, False, False]), buy_on([True, False, True, False])),
        exit_rules=(StopLoss(percent=2),),
        combine=Combine.ANY_OF,
    )

    assert system.entry_signals(closing_at([100, 100, 100, 100])).tolist() == [True, True, True, False]


def test_all_of_by_default(buy_on, closing_at):
    system = System(
        name="two-entries",
        entry_rules=(buy_on([True, True, False, False]), buy_on([True, False, True, False])),
        exit_rules=(StopLoss(percent=2),),
    )

    assert system.combine == Combine.ALL_OF
    assert system.entry_signals(closing_at([100, 100, 100, 100])).tolist() == [True, False, False, False]


def test_first_rule_hit_sells(buy_on, trade, bars):
    days = bars([(100, 100, 100, 100), (100, 101, 99, 101), (99, 100, 97, 99)])
    system = System(
        name="stop-or-one-day",
        entry_rules=(buy_on([True, False, False]),),
        exit_rules=(StopLoss(percent=2), HoldingDays(days=1)),
    )

    assert system.first_exit(trade, days) == Exit(days.index[1], 101, ExitReason.HOLDING_DAYS)


def test_no_rule_hit(buy_on, trade, closing_at):
    system = System(
        name="stop-or-target",
        entry_rules=(buy_on([True, False]),),
        exit_rules=(StopLoss(percent=2), ProfitTarget(percent=5)),
    )

    assert system.first_exit(trade, closing_at([100, 101])) is None


@pytest.mark.parametrize(
    "exit_rules, price, reason",
    [
        pytest.param(
            (StopLoss(percent=2), ProfitTarget(percent=5), HoldingDays(days=1), PirDpoAbove(level=75, ma_window=2, pir_window=3)),
            98, ExitReason.STOP, id="stop-first",
        ),
        pytest.param(
            (ProfitTarget(percent=5), HoldingDays(days=1), PirDpoAbove(level=75, ma_window=2, pir_window=3)),
            105, ExitReason.TARGET, id="then-target",
        ),
        pytest.param(
            (HoldingDays(days=1), PirDpoAbove(level=75, ma_window=2, pir_window=3)),
            110, ExitReason.HOLDING_DAYS, id="then-holding-days",
        ),
    ],
)
def test_same_day_order(buy_on, trade, bars, exit_rules, price, reason):
    """The last bar hits every rule; the list order must not matter."""
    days = bars([
        (100, 100, 100, 100),
        (110, 110, 110, 110),
        (120, 120, 120, 120),
        (110, 110, 110, 110),
        (100, 100, 100, 100),
        (101, 112, 97, 110),
    ])
    bought_low = replace(trade, entry_date=days.index[4])
    system = System(
        name="all-hit",
        entry_rules=(buy_on([False, False, False, False, True, False]),),
        exit_rules=exit_rules,
    )
    reversed_system = replace(system, exit_rules=exit_rules[::-1])

    assert system.first_exit(bought_low, days) == Exit(days.index[5], price, reason)
    assert reversed_system.first_exit(bought_low, days) == Exit(days.index[5], price, reason)


def test_no_entry_rules():
    with pytest.raises(SystemWithoutRulesError) as error:
        System(name="no-entries", entry_rules=(), exit_rules=(StopLoss(percent=2),))

    assert str(error.value) == 'System "no-entries" needs at least one entry rule and one exit rule.'


def test_no_exit_rules(buy_on):
    with pytest.raises(SystemWithoutRulesError):
        System(name="no-exits", entry_rules=(buy_on([True]),), exit_rules=())
