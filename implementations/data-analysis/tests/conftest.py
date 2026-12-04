from dataclasses import dataclass

import pandas as pd
import pytest

from data_analysis.domain.trade import ClosedTrade, Exit, ExitReason, OpenTrade


@dataclass(frozen=True)
class _BuyOn:
    """An entry rule with fixed signals, one per bar of the full history (fails on a shorter one)."""
    days: tuple[bool, ...]

    def signals(self, bars: pd.DataFrame) -> pd.Series:
        return pd.Series(self.days, index=bars.index)


@pytest.fixture
def buy_on():
    """Builds an entry rule that buys on the `True` days."""
    def build(days):
        return _BuyOn(tuple(days))
    return build


@pytest.fixture
def daily():
    """Builds a close series, one value per calendar day."""
    def build(values):
        return pd.Series(values, index=pd.date_range("2026-01-05", periods=len(values), freq="D"), dtype=float)
    return build


@pytest.fixture
def bars():
    """Builds daily bars from (open, high, low, close) rows, one per calendar day from 2026-01-05."""
    def build(rows):
        dates = pd.date_range("2026-01-05", periods=len(rows), freq="D")
        return pd.DataFrame(rows, index=dates, columns=["open", "high", "low", "close"], dtype=float)
    return build


@pytest.fixture
def closing_at(bars):
    """Builds flat daily bars: all four prices are the day's close."""
    def build(closes):
        return bars([(close, close, close, close) for close in closes])
    return build


@pytest.fixture
def ranging(bars):
    """Builds daily bars that close at 100, each with its own distance from low to high."""
    def build(ranges):
        return bars([(100, 100 + size / 2, 100 - size / 2, 100) for size in ranges])
    return build


@pytest.fixture
def trade():
    """SPY bought at 100 on the first day of `bars`."""
    return OpenTrade(ticker="SPY", entry_date=pd.Timestamp("2026-01-05"), entry_price=100)


@pytest.fixture
def closed_trade(trade):
    """Builds a closed SPY trade: quantity 100 bought at 100 (10,000), sold at `exit_price` after `days_held` bars."""
    def build(exit_price, days_held):
        return ClosedTrade(
            open_trade=trade,
            exit=Exit.at_close(trade.entry_date + pd.Timedelta(days=days_held), exit_price, ExitReason.HOLDING_DAYS),
            quantity=100,
            days_held=days_held,
        )
    return build
