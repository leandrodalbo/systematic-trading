import pytest

from data_analysis.backtest.position_size import find_position_size
from data_analysis.core.errors import RiskToleranceError


def test_no_drops(bars_over, closed_trade):
    bars = bars_over(years=1, closes=[100, 105, 110])

    size = find_position_size([closed_trade(110, days_held=2)], bars, drawdown_limit=10, certainty=75)

    assert size.account_percent == 100
    assert size.car25_percent == pytest.approx(10)


def test_drop_inside_trade(bars_over, closed_trade):
    bars = bars_over(years=1, closes=[100, 85, 110])

    size = find_position_size([closed_trade(110, days_held=2)], bars, drawdown_limit=10, certainty=75)

    assert size.account_percent == 65
    assert size.car25_percent == pytest.approx(6.5)


def test_close_after_exit(bars_over, closed_trade):
    """Sold at 110 during the second day, which then closes at 80."""
    bars = bars_over(years=1, closes=[100, 80])

    size = find_position_size([closed_trade(110, days_held=1)], bars, drawdown_limit=10, certainty=75)

    assert size.account_percent == 100


def test_drop_at_limit(bars_over, closed_trade):
    bars = bars_over(years=1, closes=[100, 90, 100])

    size = find_position_size([closed_trade(100, days_held=2)], bars, drawdown_limit=10, certainty=75)

    assert size.account_percent == 100


@pytest.mark.parametrize(
    "certainty, account_percent, car25_percent",
    [
        pytest.param(75, 65, 3.8503, id="one-loss-fits"),
        pytest.param(95, 30, 2.0270, id="two-losses-fit"),
    ],
)
def test_certainty(bars_over, closed_trade, certainty, account_percent, car25_percent):
    """Two trades per sequence, drawn from two winners and a loser: 56% have a loss, 11% have two."""
    trades = [closed_trade(130, days_held=1), closed_trade(130, days_held=1), closed_trade(85, days_held=1)]
    bars = bars_over(years=3, closes=[100])

    size = find_position_size(trades, bars, drawdown_limit=10, certainty=certainty)

    assert size.account_percent == account_percent
    assert size.car25_percent == pytest.approx(car25_percent, abs=0.0001)


def test_small_losses(bars_over, closed_trade):
    bars = bars_over(years=1, closes=[100, 99])

    size = find_position_size([closed_trade(99, days_held=1)], bars, drawdown_limit=10, certainty=75)

    assert size.account_percent == 100
    assert size.car25_percent == pytest.approx(-1)


def test_too_risky(bars_over, closed_trade):
    trades = [closed_trade(80, days_held=1)] * 10
    bars = bars_over(years=1, closes=[100, 80])

    size = find_position_size(trades, bars, drawdown_limit=10, certainty=75)

    assert (size.account_percent, size.car25_percent) == (0, 0)


def test_no_trades(bars_over):
    size = find_position_size([], bars_over(years=1, closes=[100]), drawdown_limit=10, certainty=75)

    assert (size.account_percent, size.car25_percent) == (None, None)


def test_at_least_one_trade(bars_over, closed_trade):
    """One trade in ten years is less than one in the two years ahead."""
    bars = bars_over(years=10, closes=[100, 85, 110])

    size = find_position_size([closed_trade(110, days_held=2)], bars, drawdown_limit=10, certainty=75)

    assert size.account_percent == 65
    assert size.car25_percent == pytest.approx(3.1988, abs=0.0001)


def test_same_result_twice(bars_over, closed_trade):
    trades = [closed_trade(exit_price, days_held=1) for exit_price in (91, 94, 98, 101, 103, 106, 107, 112)]
    bars = bars_over(years=1, closes=[100])

    first = find_position_size(trades, bars, drawdown_limit=10, certainty=75)
    second = find_position_size(trades, bars, drawdown_limit=10, certainty=75)

    assert first == second


@pytest.mark.parametrize("drawdown_limit, certainty", [(1, 1), (100, 100)])
def test_lowest_and_highest_percents(bars_over, closed_trade, drawdown_limit, certainty):
    bars = bars_over(years=1, closes=[100, 110])

    size = find_position_size([closed_trade(110, days_held=1)], bars, drawdown_limit, certainty)

    assert size.account_percent == 100


@pytest.mark.parametrize("drawdown_limit, certainty", [(0.1, 75), (101, 75), (10, 0.75), (10, 101)])
def test_percent_out_of_range(bars_over, closed_trade, drawdown_limit, certainty):
    bars = bars_over(years=1, closes=[100, 110])

    with pytest.raises(RiskToleranceError) as error:
        find_position_size([closed_trade(110, days_held=1)], bars, drawdown_limit, certainty)

    assert str(error.value) == "Drawdown limit and certainty must be from 1 to 100 (75, not 0.75)."
