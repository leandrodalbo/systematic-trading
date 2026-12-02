"""Bandy's PIRDPO system (chapter 5) with draft rules, on QQQ and BTC: prints their summaries side by side.

Each ticker has its own buy and sell levels; no stop, no holding days (picked in-sample, 2026-12-02).
"""

from dataclasses import dataclass

from report import finished, print_summaries

from data_analysis.backtest.run import run_backtest
from data_analysis.core.constants import (
    PIR_DPO_SYSTEM_MA_WINDOW,
    PIR_DPO_SYSTEM_PIR_WINDOW,
)
from data_analysis.data.bars import load_bars
from data_analysis.domain.market import AssetClass, BarColumn
from data_analysis.domain.summary import Summary
from data_analysis.domain.trade import SystemTradeSetup
from data_analysis.systems.pir_dpo import pir_dpo_signals

SYSTEM = "pir-dpo-system"
SETUP = SystemTradeSetup(system=SYSTEM)
INITIAL_EQUITY = 100_000
TRADE_SIZE = 10_000


@dataclass(frozen=True)
class _Ticker:
    symbol: str
    asset_class: AssetClass
    buy_below: float
    sell_above: float


TICKERS = (
    _Ticker("QQQ", AssetClass.STOCK, buy_below=25, sell_above=75),
    _Ticker("BTC/USD", AssetClass.CRYPTO, buy_below=10, sell_above=50),
)


def main() -> None:
    header = (f"{SYSTEM}: MA {PIR_DPO_SYSTEM_MA_WINDOW}, PIR {PIR_DPO_SYSTEM_PIR_WINDOW}, no stop, "
              f"no holding days, {TRADE_SIZE:,} per trade on {INITIAL_EQUITY:,}")
    print_summaries(header, dict(_backtest(ticker) for ticker in TICKERS))


def _backtest(ticker: _Ticker) -> tuple[str, Summary]:
    """One backtest over every finished bar: its label (ticker, levels and years) and its summary."""
    bars = finished(load_bars(ticker.symbol, ticker.asset_class))
    entries, exits = pir_dpo_signals(
        bars[BarColumn.CLOSE], buy_below=ticker.buy_below, sell_above=ticker.sell_above
    )
    trades, equity = run_backtest(
        bars=bars,
        entries=entries,
        setup=SETUP,
        ticker=ticker.symbol,
        start=bars.index[0],
        end=bars.index[-1],
        initial_equity=INITIAL_EQUITY,
        trade_size=TRADE_SIZE,
        exits=exits,
    )
    label = f"{ticker.symbol} {ticker.buy_below}/{ticker.sell_above} {bars.index[0]:%Y}–{bars.index[-1]:%Y}"
    return label, Summary.from_run(trades, equity, INITIAL_EQUITY)


if __name__ == "__main__":
    main()
