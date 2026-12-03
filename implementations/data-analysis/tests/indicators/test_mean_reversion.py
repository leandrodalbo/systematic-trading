import math

import pytest

from data_analysis.indicators.mean_reversion import (
    detrended_price_oscillator,
    position_in_range,
    relative_strength_index,
    z_score,
)


def test_z_score_above_mean(daily):
    # mean 2, sample std dev 1
    assert z_score(daily([1, 2, 3]), window=3).iloc[-1] == pytest.approx(1.0)


def test_z_score_below_mean(daily):
    assert z_score(daily([3, 2, 1]), window=3).iloc[-1] == pytest.approx(-1.0)


def test_z_score_needs_full_window(daily):
    assert math.isnan(z_score(daily([1, 2, 3]), window=3).iloc[1])


def test_dpo_below_average(daily):
    # 20 is outside the window; average of 10, 12, 8 is 10
    assert detrended_price_oscillator(daily([20, 10, 12, 8]), window=3).iloc[-1] == pytest.approx(-20.0)


def test_dpo_above_average(daily):
    # 5 is outside the window; average of 9, 9, 12 is 10
    assert detrended_price_oscillator(daily([5, 9, 9, 12]), window=3).iloc[-1] == pytest.approx(20.0)


@pytest.mark.parametrize(
    "values, expected",
    [
        pytest.param([10, 20, 15], 50.0, id="middle"),
        pytest.param([10, 15, 20], 100.0, id="highest"),
        pytest.param([20, 15, 10], 0.0, id="lowest"),
        pytest.param([100, 10, 20, 15], 50.0, id="old-value-drops-out"),
        pytest.param([-4, 0, -2], 50.0, id="negative"),
        pytest.param([-10, 10, 0], 50.0, id="crossing-zero"),
        pytest.param([5, 5, 6], 100.0, id="rise-after-flat"),
        pytest.param([5, 5, 4], 0.0, id="drop-after-flat"),
        pytest.param([10, math.nan, 15, 20, 17.5], 50.0, id="after-missing-day"),
        pytest.param([math.nan, 10, 20, 15], 50.0, id="after-leading-nan"),
        pytest.param([1.0, 1.0000001, 1.00000005], 50.0, id="tiny-differences"),
        pytest.param([1e12, 3e12, 2e12], 50.0, id="large-values"),
    ],
)
def test_pir(daily, values, expected):
    assert position_in_range(daily(values), window=3).iloc[-1] == pytest.approx(expected)


@pytest.mark.parametrize(
    "values, window, not_ready",
    [
        pytest.param([10, 20, 15, 12], 3, [True, True, False, False], id="needs-full-window"),
        pytest.param([10, 20, 15], 3, [True, True, False], id="window-equals-length"),
        pytest.param([1, 2], 3, [True, True], id="short-series"),
        pytest.param([5, 5, 5], 3, [True, True, True], id="flat-window"),
        pytest.param([1, 2, 3], 1, [True, True, True], id="window-of-one"),
        pytest.param([10, math.nan, 15, 20, 17.5], 3, [True, True, True, True, False], id="missing-day"),
        pytest.param([math.nan, 10, 20, 15], 3, [True, True, True, False], id="leading-nan"),
    ],
)
def test_pir_not_ready(daily, values, window, not_ready):
    assert position_in_range(daily(values), window=window).isna().tolist() == not_ready


def test_pir_empty_series(daily):
    assert position_in_range(daily([]), window=3).empty


@pytest.mark.parametrize(
    "closes, expected",
    [
        pytest.param([10, 11, 8], 25.0, id="mostly-down"),
        pytest.param([10, 11, 12], 100.0, id="all-up"),
        pytest.param([12, 11, 10], 0.0, id="all-down"),
        pytest.param([10, 10, 11], 100.0, id="rise-after-flat"),
        pytest.param([50, 10, 11, 8], 25.0, id="old-move-drops-out"),
    ],
)
def test_rsi(daily, closes, expected):
    assert relative_strength_index(daily(closes), window=2).iloc[-1] == pytest.approx(expected)


@pytest.mark.parametrize(
    "closes, not_ready",
    [
        pytest.param([10, 11, 8], [True, True, False], id="needs-full-window"),
        pytest.param([10, 10, 10], [True, True, True], id="flat-window"),
    ],
)
def test_rsi_not_ready(daily, closes, not_ready):
    assert relative_strength_index(daily(closes), window=2).isna().tolist() == not_ready
