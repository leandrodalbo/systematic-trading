"""Bandy's PIRDPO system (chapter 5) with draft rules, on QQQ and BTC: prints their summaries side by side."""

from report import finished, print_summaries

from data_analysis.backtest.run import run_backtest
from data_analysis.core.constants import (
    PIR_DPO_SYSTEM_BUY_BELOW,
    PIR_DPO_SYSTEM_MA_WINDOW,
    PIR_DPO_SYSTEM_PIR_WINDOW,
    PIR_DPO_SYSTEM_SELL_ABOVE,
)
from data_analysis.data.bars import load_bars
from data_analysis.domain.market import AssetClass, BarColumn
from data_analysis.domain.summary import Summary
from data_analysis.domain.trade import SystemTradeSetup
from data_analysis.systems.pir_dpo import pir_dpo_signals

SYSTEM = "pir-dpo-system"
STOP_PERCENT = 5
SETUP = SystemTradeSetup(system=SYSTEM, stop_percent=STOP_PERCENT)
INITIAL_EQUITY = 100_000
TRADE_SIZE = 10_000
TICKERS = (
    ("QQQ", AssetClass.STOCK),
    ("BTC/USD", AssetClass.CRYPTO),
)


def main() -> None:
    header = (f"{SYSTEM}: MA {PIR_DPO_SYSTEM_MA_WINDOW}, PIR {PIR_DPO_SYSTEM_PIR_WINDOW}, "
              f"buy < {PIR_DPO_SYSTEM_BUY_BELOW}, sell > {PIR_DPO_SYSTEM_SELL_ABOVE}, stop {STOP_PERCENT}%, "
              f"{TRADE_SIZE:,} per trade on {INITIAL_EQUITY:,}")
    print_summaries(header, dict(_backtest(symbol, asset_class) for symbol, asset_class in TICKERS))


def _backtest(symbol: str, asset_class: AssetClass) -> tuple[str, Summary]:
    """One backtest over every finished bar: its label (ticker and years) and its summary."""
    bars = finished(load_bars(symbol, asset_class))
    entries, exits = pir_dpo_signals(bars[BarColumn.CLOSE])
    trades, equity = run_backtest(
        bars=bars,
        entries=entries,
        setup=SETUP,
        ticker=symbol,
        start=bars.index[0],
        end=bars.index[-1],
        initial_equity=INITIAL_EQUITY,
        trade_size=TRADE_SIZE,
        exits=exits,
    )
    label = f"{symbol} {bars.index[0]:%Y}–{bars.index[-1]:%Y}"
    return label, Summary.from_run(trades, equity, INITIAL_EQUITY)


if __name__ == "__main__":
    main()
