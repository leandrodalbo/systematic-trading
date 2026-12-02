from dataclasses import replace

import pytest

from data_analysis.domain.trade import Exit, ExitReason, OpenTrade, SystemTradeSetup


def test_open_trade(trade, setup):
    opened = OpenTrade.from_entry(ticker=trade.ticker, entry_date=trade.entry_date, entry_close=100, setup=setup)

    assert opened == trade


def test_zero_stop_at_entry(trade, setup):
    no_room = replace(setup, stop_percent=0)

    opened = OpenTrade.from_entry(ticker=trade.ticker, entry_date=trade.entry_date, entry_close=100, setup=no_room)

    assert opened.stop_price == pytest.approx(100)


def test_no_exit(trade, bar, exit_date):
    assert trade.exit_on(exit_date, bar(open=100, high=101, low=99, close=100), days_held=3) is None
    assert trade.exit_on(exit_date, bar(open=100, high=104.99, low=98.01, close=104), days_held=6) is None


def test_exit_at_stop(trade, bar, exit_date):
    at_stop = Exit(date=exit_date, price=98, reason=ExitReason.STOP)
    gap_down = Exit(date=exit_date, price=96, reason=ExitReason.STOP)

    assert trade.exit_on(exit_date, bar(open=99, high=100, low=97, close=99), days_held=3) == at_stop
    assert trade.exit_on(exit_date, bar(open=99, high=100, low=98, close=99), days_held=3) == at_stop
    assert trade.exit_on(exit_date, bar(open=96, high=97, low=95, close=96), days_held=3) == gap_down


def test_exit_at_target(trade, bar, exit_date):
    at_target = Exit(date=exit_date, price=105, reason=ExitReason.TARGET)

    assert trade.exit_on(exit_date, bar(open=101, high=106, low=100, close=104), days_held=3) == at_target
    assert trade.exit_on(exit_date, bar(open=101, high=105, low=100, close=104), days_held=3) == at_target
    assert trade.exit_on(exit_date, bar(open=107, high=108, low=106, close=107), days_held=3) == at_target


def test_exit_at_close(trade, bar, exit_date):
    at_close = Exit(date=exit_date, price=102, reason=ExitReason.HOLDING_DAYS)

    assert trade.exit_on(exit_date, bar(open=101, high=103, low=100, close=102), days_held=7) == at_close
    assert trade.exit_on(exit_date, bar(open=101, high=103, low=100, close=102), days_held=8) == at_close


def test_exit_order(trade, bar, exit_date):
    at_stop = Exit(date=exit_date, price=98, reason=ExitReason.STOP)
    at_target = Exit(date=exit_date, price=105, reason=ExitReason.TARGET)

    assert trade.exit_on(exit_date, bar(open=100, high=106, low=97, close=100), days_held=3) == at_stop
    assert trade.exit_on(exit_date, bar(open=101, high=106, low=100, close=104), days_held=7) == at_target
    assert trade.exit_on(exit_date, bar(open=99, high=100, low=97, close=99), days_held=7) == at_stop


def test_exit_on_signal(trade, trade_with, bar, exit_date):
    on_signal = Exit(date=exit_date, price=102, reason=ExitReason.EXIT_SIGNAL)
    stop_only = trade_with(target_percent=None, holding_days=None)

    assert trade.exit_on(exit_date, bar(open=101, high=103, low=100, close=102), days_held=3, exit_signal=True) == on_signal
    assert stop_only.exit_on(exit_date, bar(open=101, high=1000, low=100, close=102), days_held=1000, exit_signal=True) == on_signal


def test_priority_before_signal(trade, bar, exit_date):
    at_stop = Exit(date=exit_date, price=98, reason=ExitReason.STOP)
    at_target = Exit(date=exit_date, price=105, reason=ExitReason.TARGET)
    at_close = Exit(date=exit_date, price=102, reason=ExitReason.HOLDING_DAYS)

    assert trade.exit_on(exit_date, bar(open=100, high=101, low=97, close=100), days_held=3, exit_signal=True) == at_stop
    assert trade.exit_on(exit_date, bar(open=101, high=106, low=100, close=104), days_held=3, exit_signal=True) == at_target
    assert trade.exit_on(exit_date, bar(open=101, high=103, low=100, close=102), days_held=7, exit_signal=True) == at_close


def test_setup_all_off_by_default():
    bare = SystemTradeSetup(system="pirdpo")

    assert (bare.stop_percent, bare.target_percent, bare.holding_days) == (None, None, None)


def test_all_off(trade_with, bar, exit_date):
    all_off = trade_with(stop_percent=None, target_percent=None, holding_days=None)

    assert (all_off.stop_price, all_off.target_price) == (None, None)
    assert all_off.exit_on(exit_date, bar(open=100, high=1000, low=1, close=100), days_held=1000) is None


@pytest.mark.parametrize(
    "changes, low, high, days_held, price, reason",
    [
        pytest.param({"stop_percent": None}, 50, 106, 3, 105, ExitReason.TARGET, id="target-without-stop"),
        pytest.param({"target_percent": None}, 100, 1000, 7, 102, ExitReason.HOLDING_DAYS, id="close-without-target"),
        pytest.param({"target_percent": None, "holding_days": None}, 97, 1000, 1000, 98, ExitReason.STOP, id="stop-only"),
    ],
)
def test_exit_with_some_off(trade_with, bar, exit_date, changes, low, high, days_held, price, reason):
    result = trade_with(**changes).exit_on(exit_date, bar(open=101, high=high, low=low, close=102), days_held=days_held)

    assert result == Exit(date=exit_date, price=price, reason=reason)
