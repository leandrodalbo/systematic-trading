# Phase 04 — Build the System (the final project)

**Goal:** turn the Phase 03 one-pager into code: a signal generator plus a backtest engine that scores it. This is the "Mean Reversion Trading System" deliverable.

## Learn

- Vectorized vs. event-driven backtesting, and why event-driven avoids look-ahead bias
- Position sizing basics; honest fees + slippage (from Phase 01)
- Reporting: equity curve, drawdown curve, win rate, average win/loss, Sharpe
- Momentum and pairs/cointegration, as contrast: what mean reversion *isn't*
- Machine learning basics: regression and simple neural networks on stock prices

## Read

1. *Python Machine Learning By Example* (4th ed.) — Yuxi (Hayden) Liu — [Amazon](https://www.amazon.co.uk/s?k=Python+Machine+Learning+By+Example+Yuxi+Liu). Moved here from Phase 09 (user, 2026-12-05). Read first, before Chan: machine learning in Python helps the job search. General ML, not finance: read for how it works, not trading advice. Chapters 1 (skim if scikit-learn/PyTorch is rusty), 5 and 6 (stock prices with regression, then ANNs). ~120 of 518 pages ≈ **8 days**. Read more chapters if it helps with jobs. Notes go in `knowledge/machine-learning-notes.md`. Any model result stays in-sample until Phase 05 checks it: say so on the site and on X.
2. *Algorithmic Trading: Winning Strategies and Their Rationale* — Ernest Chan — [Amazon](https://www.amazon.co.uk/s?k=Algorithmic+Trading+Ernest+Chan+Winning+Strategies). For the momentum/pairs contrast. ~224 pages ≈ **11 days**. Read while building. Notes go in `knowledge/algorithmic-trading-notes.md`.

## Free tools

- Python (`pandas`): indicators, signals, a hand-rolled bar-by-bar backtest loop. Hand-rolling teaches more than a framework the first time. Write the signal code so the backtest and the live service (Phase 07) call the same functions ([knowledge/architecture.md](knowledge/architecture.md)).
- `matplotlib` for report charts.
- `vectorbt` (optional, later): fast parameter sweeps once the hand-rolled version works.

## Steps

1. Implement the signal generator from the Phase 03 rules on the Phase 02 data.
2. Build a backtest engine: bar-by-bar, fees/slippage applied, every trade logged.
3. Report: equity curve, drawdown curve, win rate, average win/loss, Sharpe.
4. Run on one stock and one crypto pair, 5+ years (Alpaca's crypto history from 2021 is enough).
5. Sanity-check the equity curve against what you know about the instrument. Suspicious spikes usually mean a bug (look-ahead, data gap, fee error).

## Milestone

- [ ] A backtest report for your mean-reversion system across one stock and
      one crypto pair, 5+ years of data.

**Next:** [05-statistical-validation.md](05-statistical-validation.md)
