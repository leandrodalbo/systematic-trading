# Phase 03 — Strategy Families

**Goal:** understand mean reversion well enough to explain why it works, and when it stops working. Then learn to read a company's fundamentals.

**Status: in progress (started 2026-11-21).** Notes: [knowledge/mean-reversion-notes.md](knowledge/mean-reversion-notes.md).

## Learn

- Z-score of price vs. moving average, Bollinger Bands, RSI(2) reversion (Larry Connors)
- Regimes: mean reversion works in ranging markets, fails badly in strong trends
- Fundamentals: financial statements and valuation

## Read (1 hr/day, one notes file per book)

1. *Mean Reversion Trading Systems* — Howard Bandy — [Amazon](https://www.amazon.co.uk/s?k=Mean+Reversion+Trading+Systems+Howard+Bandy). Read first, it's the spec for the final project. ~342 pages ≈ **17 days**, front to back; the later chapters with named example systems are the most reusable. Read for design and validation logic only: its code is AmiBroker AFL, so reimplement every formula yourself in Phase 04.
2. *Advanced Stocks Analysis – A Fundamentalist Approach* — Luciano Storelli — [Amazon](https://www.amazon.co.uk/dp/B0C5YQLBZ5). Fundamental analysis (financial statements, valuation), not quant. Notes go in `knowledge/fundamentals-notes.md`.

## Free tools

- Python notebook (`pandas`) on the Phase 02 CSVs: plot a z-score or RSI(2) on your own data. This becomes the start of the Phase 04 strategy code.

## Steps

1. Read Bandy, noting rules, not AFL syntax.
2. Pick your entry/exit rules (e.g. z-score of price vs. 20-day mean; exit at the mean or a stop-loss).
3. Write the one-pager: a "My strategy" section at the end of the [Bandy notes](knowledge/mean-reversion-notes.md).
4. Read Storelli.

## Milestone

- [ ] A written one-pager: your strategy's entry rule, exit rule, and the
      market condition (ranging vs. trending) it depends on.

**Next:** [04-build-the-system.md](04-build-the-system.md)
