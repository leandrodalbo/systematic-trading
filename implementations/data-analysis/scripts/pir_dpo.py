"""Bandy's PIRDPO system (chapter 5) with draft rules, on QQQ and BTC: prints each ticker as it is and with
one entry filter (chapter 8), side by side, with the position size of each.

Each ticker has its own buy and sell levels; no stop, no holding days (picked in-sample, 2026-12-02).
Each ticker has one filter, picked before seeing the results (2026-12-05). Both versions of a ticker
start on the bar its filter is ready, so they trade over the same days.
"""

from dataclasses import asdict, dataclass, replace

import pandas as pd
from report import finished, print_table

from data_analysis.backtest.position_size import find_position_size
from data_analysis.backtest.run import run_backtest
from data_analysis.core.constants import (
    LONG_AVERAGE_WINDOW,
    PIR_DPO_SYSTEM,
    PIR_DPO_SYSTEM_MA_WINDOW,
    PIR_DPO_SYSTEM_PIR_WINDOW,
)
from data_analysis.data.bars import load_bars
from data_analysis.domain.market import AssetClass
from data_analysis.domain.summary import Summary
from data_analysis.rules.entries import AtrRankReaches, PriceAboveAverage
from data_analysis.systems.pir_dpo import pir_dpo_system
from data_analysis.systems.system import System

INITIAL_EQUITY = 100_000
TRADE_SIZE = 10_000
DRAWDOWN_LIMIT_PERCENT = 10
CERTAINTY_PERCENT = 75
ATR_RANK_LEVEL = 50


type _Filter = AtrRankReaches | PriceAboveAverage


@dataclass(frozen=True)
class _Ticker:
    symbol: str
    asset_class: AssetClass
    buy_below: float
    sell_above: float
    entry_filter: _Filter
    filter_label: str


TICKERS = (
    _Ticker(
        symbol="QQQ",
        asset_class=AssetClass.STOCK,
        buy_below=25,
        sell_above=75,
        entry_filter=AtrRankReaches(ATR_RANK_LEVEL),
        filter_label="ATR",
    ),
    _Ticker(
        symbol="BTC/USD",
        asset_class=AssetClass.CRYPTO,
        buy_below=10,
        sell_above=50,
        entry_filter=PriceAboveAverage(),
        filter_label=f"MA {LONG_AVERAGE_WINDOW}",
    ),
)


def main() -> None:
    header = (f"{PIR_DPO_SYSTEM}: MA {PIR_DPO_SYSTEM_MA_WINDOW}, PIR {PIR_DPO_SYSTEM_PIR_WINDOW}, no stop, "
              f"no holding days, {TRADE_SIZE:,} per trade on {INITIAL_EQUITY:,}; position size for at most "
              f"{DRAWDOWN_LIMIT_PERCENT}% drawdown in {CERTAINTY_PERCENT}% of futures")
    print_table(header, dict(column for ticker in TICKERS for column in _versions(ticker)))


def _versions(ticker: _Ticker) -> list[tuple[str, dict[str, float | None]]]:
    """The ticker as it is and with its filter, each with its label (ticker, levels, filter and years).

    Both start on the bar the filter is ready.
    """
    bars = finished(load_bars(ticker.symbol, ticker.asset_class))
    start = bars.index[_ready_bars(ticker.entry_filter) - 1]
    current, filtered = _systems(ticker)
    levels = f"{ticker.symbol} {ticker.buy_below}/{ticker.sell_above}"
    years = f"{start:%Y}–{bars.index[-1]:%Y}"
    return [
        (f"{levels} {years}", _backtest(current, ticker.symbol, bars, start)),
        (f"{levels} + {ticker.filter_label} {years}", _backtest(filtered, ticker.symbol, bars, start)),
    ]


def _ready_bars(entry_filter: _Filter) -> int:
    """How many bars the filter needs before its first value."""
    match entry_filter:
        case AtrRankReaches():
            # The rank's first window starts on the ATR's first value.
            return entry_filter.atr_window + entry_filter.rank_window - 1
        case PriceAboveAverage():
            return entry_filter.window


def _systems(ticker: _Ticker) -> tuple[System, System]:
    """The ticker's PIRDPO system as it is, and with its filter added to the entry rules."""
    current = pir_dpo_system(buy_below=ticker.buy_below, sell_above=ticker.sell_above)
    return current, replace(current, entry_rules=(*current.entry_rules, ticker.entry_filter))


def _backtest(system: System, symbol: str, bars: pd.DataFrame, start: pd.Timestamp) -> dict[str, float | None]:
    """One backtest from `start` to the last bar: its summary and its position size, as one column."""
    trades, equity = run_backtest(
        bars=bars,
        system=system,
        ticker=symbol,
        start=start,
        end=bars.index[-1],
        initial_equity=INITIAL_EQUITY,
        trade_size=TRADE_SIZE,
    )
    position_size = find_position_size(trades, bars.loc[start:], DRAWDOWN_LIMIT_PERCENT, CERTAINTY_PERCENT)
    return asdict(Summary.from_run(trades, equity, INITIAL_EQUITY)) | asdict(position_size)


if __name__ == "__main__":
    main()
