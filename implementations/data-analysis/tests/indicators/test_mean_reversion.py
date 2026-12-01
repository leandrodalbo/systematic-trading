import math

import pytest

from data_analysis.indicators.mean_reversion import detrended_price_oscillator, z_score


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
