import pytest

from data_analysis.domain.market import MarketDirection
from data_analysis.rules.entries import (
    AtrRankReaches,
    ConsecutiveDays,
    PirDpoBelow,
    PriceAboveAverage,
)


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
    "level, ranges, expected",
    [
        pytest.param(50, [2, 3, 4], [False, False, True], id="above-the-level"),
        pytest.param(50, [2, 4, 3], [False, False, True], id="on-the-level"),
        pytest.param(75, [2, 4, 3], [False, False, False], id="below-the-level"),
        pytest.param(50, [4, 4, 4], [False, False, False], id="flat"),
        pytest.param(50, [2, 4], [False, False], id="not-ready"),
    ],
)
def test_atr_rank_reaches(ranging, level, ranges, expected):
    rule = AtrRankReaches(level=level, atr_window=1, rank_window=3)

    assert rule.signals(ranging(ranges)).tolist() == expected


@pytest.mark.parametrize(
    "closes, expected",
    [
        pytest.param([10, 12], [False, True], id="above"),
        pytest.param([12, 10], [False, False], id="below"),
        pytest.param([10, 10], [False, False], id="on-the-average"),
        pytest.param([10], [False], id="not-ready"),
    ],
)
def test_price_above_average(closing_at, closes, expected):
    rule = PriceAboveAverage(window=2)

    assert rule.signals(closing_at(closes)).tolist() == expected


@pytest.mark.parametrize(
    "rule, expected",
    [
        pytest.param(AtrRankReaches(level=50), AtrRankReaches(level=50, atr_window=14, rank_window=100), id="atr-rank-reaches"),
        pytest.param(PriceAboveAverage(), PriceAboveAverage(window=200), id="price-above-average"),
    ],
)
def test_default_lengths(rule, expected):
    assert rule == expected


@pytest.mark.parametrize(
    "rule",
    [
        pytest.param(ConsecutiveDays(days=3, direction=MarketDirection.BEARISH), id="consecutive-days"),
        pytest.param(PirDpoBelow(level=25, ma_window=2, pir_window=3), id="pir-dpo-below"),
        pytest.param(AtrRankReaches(level=50, atr_window=1, rank_window=3), id="atr-rank-reaches"),
        pytest.param(PriceAboveAverage(window=2), id="price-above-average"),
    ],
)
def test_keeps_dates(closing_at, rule):
    days = closing_at([10, 9, 8, 7])

    assert rule.signals(days).index.equals(days.index)
