import math

import pytest

from data_analysis.indicators.volatility import average_true_range_percent, percent_rank


@pytest.mark.parametrize(
    "rows, expected",
    [
        pytest.param([(100, 103, 97, 100)], 6.0, id="first-day"),
        pytest.param([(100, 100, 100, 100), (100, 104, 98, 100)], 6.0, id="high-to-low"),
        pytest.param([(90, 90, 90, 90), (98, 104, 98, 100)], 14.0, id="gap-up"),
        pytest.param([(110, 110, 110, 110), (102, 104, 98, 100)], 12.0, id="gap-down"),
        pytest.param([(200, 203, 197, 200)], 3.0, id="percent-of-close"),
    ],
)
def test_true_range(bars, rows, expected):
    assert average_true_range_percent(bars(rows), window=1).iloc[-1] == pytest.approx(expected)


def test_atr_averages_the_window(bars):
    # 40 is outside the window; average of 4 and 8 is 6
    rows = [(100, 120, 80, 100), (100, 102, 98, 100), (100, 104, 96, 100)]

    assert average_true_range_percent(bars(rows), window=2).iloc[-1] == pytest.approx(6.0)


def test_atr_needs_full_window(bars):
    rows = [(100, 102, 98, 100), (100, 104, 96, 100)]

    assert average_true_range_percent(bars(rows), window=2).isna().tolist() == [True, False]


@pytest.mark.parametrize(
    "values, expected",
    [
        pytest.param([10, 20, 15], 50.0, id="middle"),
        pytest.param([10, 15, 20], 100.0, id="highest"),
        pytest.param([20, 15, 10], 0.0, id="lowest"),
        pytest.param([5, 10, 10], 50.0, id="equal-is-not-lower"),
        pytest.param([5, 5, 5], 0.0, id="flat-window"),
        pytest.param([1, 10, 20, 15], 50.0, id="old-value-drops-out"),
    ],
)
def test_percent_rank(daily, values, expected):
    assert percent_rank(daily(values), window=3).iloc[-1] == pytest.approx(expected)


@pytest.mark.parametrize(
    "values, not_ready",
    [
        pytest.param([10, 20, 15], [True, True, False], id="needs-full-window"),
        pytest.param([math.nan, 10, 20, 15], [True, True, True, False], id="leading-nan"),
    ],
)
def test_percent_rank_not_ready(daily, values, not_ready):
    assert percent_rank(daily(values), window=3).isna().tolist() == not_ready
