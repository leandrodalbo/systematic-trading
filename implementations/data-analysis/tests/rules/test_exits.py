from dataclasses import replace

import pytest

from data_analysis.domain.trade import Exit, ExitReason
from data_analysis.rules.exits import HoldingDays, PirDpoAbove, ProfitTarget, StopLoss


@pytest.mark.parametrize(
    "exit_bar, price",
    [
        pytest.param((99, 100, 97, 99), 98, id="below-the-stop"),
        pytest.param((99, 100, 98, 99), 98, id="on-the-stop"),
        pytest.param((96, 97, 95, 96), 96, id="gap-down"),
    ],
)
def test_stop_loss(trade, bars, exit_bar, price):
    days = bars([(100, 100, 100, 100), (100, 101, 98.01, 100), exit_bar])

    assert StopLoss(percent=2).first_exit(trade, days) == Exit(days.index[2], price, ExitReason.STOP)


def test_zero_stop(trade, bars):
    days = bars([(100, 100, 100, 100), (101, 102, 100, 101)])

    assert StopLoss(percent=0).first_exit(trade, days) == Exit(days.index[1], 100, ExitReason.STOP)


@pytest.mark.parametrize(
    "exit_bar",
    [
        pytest.param((101, 106, 100, 104), id="above-the-target"),
        pytest.param((101, 105, 100, 104), id="on-the-target"),
        pytest.param((107, 108, 106, 107), id="gap-up"),
    ],
)
def test_profit_target(trade, bars, exit_bar):
    days = bars([(100, 100, 100, 100), (100, 104.99, 100, 104), exit_bar])

    assert ProfitTarget(percent=5).first_exit(trade, days) == Exit(days.index[2], 105, ExitReason.TARGET)


def test_holding_days(trade, closing_at):
    days = closing_at([100, 101, 102, 103])

    assert HoldingDays(days=2).first_exit(trade, days) == Exit(days.index[2], 102, ExitReason.HOLDING_DAYS)


def test_pir_dpo_above(trade, closing_at):
    days = closing_at([10, 11, 12, 11, 10, 11, 12])
    bought_low = replace(trade, entry_date=days.index[4], entry_price=10)

    sold = PirDpoAbove(level=75, ma_window=2, pir_window=3).first_exit(bought_low, days)

    assert sold == Exit(days.index[5], 11, ExitReason.EXIT_SIGNAL)


@pytest.mark.parametrize(
    "level, closes",
    [
        pytest.param(75, [11, 9, 11, 11], id="middle"),
        pytest.param(100, [10, 11, 12, 11, 10, 11, 12], id="on-the-level"),
        pytest.param(75, [10, 11, 12], id="not-ready"),
        pytest.param(75, [10, 10, 10, 10, 10], id="flat"),
    ],
)
def test_pir_dpo_not_above(trade, closing_at, level, closes):
    rule = PirDpoAbove(level=level, ma_window=2, pir_window=3)

    assert rule.first_exit(trade, closing_at(closes)) is None


@pytest.mark.parametrize(
    "rule",
    [
        pytest.param(StopLoss(percent=2), id="stop-loss"),
        pytest.param(ProfitTarget(percent=5), id="profit-target"),
        pytest.param(HoldingDays(days=2), id="holding-days"),
    ],
)
def test_no_exit(trade, bars, rule):
    days = bars([(100, 100, 100, 100), (100, 104.99, 98.01, 104)])

    assert rule.first_exit(trade, days) is None


@pytest.mark.parametrize(
    "rule",
    [
        pytest.param(StopLoss(percent=2), id="stop-loss"),
        pytest.param(ProfitTarget(percent=5), id="profit-target"),
        pytest.param(PirDpoAbove(level=75, ma_window=2, pir_window=3), id="pir-dpo-above"),
    ],
)
def test_no_exit_up_to_entry_day(trade, bars, rule):
    """Every bar up to the entry day hits the rule; the bar after it doesn't."""
    days = bars([
        (100, 120, 80, 100),
        (100, 120, 80, 90),
        (90, 120, 80, 80),
        (80, 120, 80, 100),
        (100, 101, 99, 100),
    ])
    bought_late = replace(trade, entry_date=days.index[3])

    assert rule.first_exit(bought_late, days) is None
