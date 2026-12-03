import pytest

from data_analysis.domain.market import MarketDirection
from data_analysis.rules.entries import ConsecutiveDays, PirDpoBelow


@pytest.mark.parametrize(
    "direction, closes, expected",
    [
        pytest.param(MarketDirection.BEARISH, [10, 9, 8, 7], [False, False, False, True], id="falling"),
        pytest.param(MarketDirection.BULLISH, [10, 11, 12, 13], [False, False, False, True], id="rising"),
        pytest.param(MarketDirection.BEARISH, [10, 9, 8, 7, 6], [False, False, False, True, True], id="longer-run"),
        pytest.param(MarketDirection.BEARISH, [10, 9, 9, 8, 7, 6], [False, False, False, False, False, True], id="flat-day-falling"),
        pytest.param(MarketDirection.BULLISH, [10, 11, 11, 12, 13, 14], [False, False, False, False, False, True], id="flat-day-rising"),
        pytest.param(MarketDirection.BULLISH, [10, 9, 8, 7], [False, False, False, False], id="wrong-direction"),
        pytest.param(MarketDirection.BEARISH, [10, 9, 8], [False, False, False], id="too-few-days"),
    ],
)
def test_consecutive_days(closing_at, direction, closes, expected):
    rule = ConsecutiveDays(days=3, direction=direction)

    assert rule.signals(closing_at(closes)).tolist() == expected


@pytest.mark.parametrize(
    "level, closes, expected",
    [
        pytest.param(25, [10, 11, 12, 11, 10, 11, 12], [False, False, False, True, True, False, False], id="bottom-quarter"),
        pytest.param(25, [11, 9, 11, 11], [False, False, False, False], id="middle"),
        pytest.param(0, [10, 11, 12, 11, 10, 11, 12], [False, False, False, False, False, False, False], id="on-the-level"),
        pytest.param(25, [12, 11, 10], [False, False, False], id="not-ready"),
        pytest.param(25, [10, 10, 10, 10, 10], [False, False, False, False, False], id="flat"),
    ],
)
def test_pir_dpo_below(closing_at, level, closes, expected):
    rule = PirDpoBelow(level=level, ma_window=2, pir_window=3)

    assert rule.signals(closing_at(closes)).tolist() == expected


@pytest.mark.parametrize(
    "rule",
    [
        pytest.param(ConsecutiveDays(days=3, direction=MarketDirection.BEARISH), id="consecutive-days"),
        pytest.param(PirDpoBelow(level=25, ma_window=2, pir_window=3), id="pir-dpo-below"),
    ],
)
def test_keeps_dates(closing_at, rule):
    days = closing_at([10, 9, 8, 7])

    assert rule.signals(days).index.equals(days.index)
