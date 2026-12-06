# Phase 09 — Specialize

**Goal:** decide what "further" means once the first system works. Open-ended: the curriculum ends, ongoing practice begins.

## Learn

- A small portfolio of uncorrelated strategies instead of one system
- Other asset classes or strategy families (momentum, pairs/cointegration)
- ML as a third signal source (next to mean reversion and a second family). Same Phase 05 validation applies: an ML model that "backtests great" is the classic self-taught trap.
- Kraken as a second crypto venue (more coins, deeper book): [knowledge/alpaca-kraken-api-notes.md](knowledge/alpaca-kraken-api-notes.md)
- If pivoting to quant-dev roles: stochastic calculus and interview probability puzzles

## Read

1. *Machine Learning for Trading* (3rd ed.) — Stefan Jansen — [Amazon](https://www.amazon.co.uk/s?k=Machine+Learning+for+Trading+Stefan+Jansen). Trading strategies with ML in Python, from research to live. 826 pages: pick the chapters when we get here.
2. *Advances in Financial Machine Learning* — Marcos López de Prado — [Amazon](https://www.amazon.co.uk/s?k=Advances+in+Financial+Machine+Learning+Lopez+de+Prado). Only once Phases 00–06 are solid, it assumes a lot. ~400 pages, ~15 pages/hr ≈ **27 days**.

## Steps

1. Pick a second family (momentum or pairs/cointegration are the natural next step).
2. Build and validate it like Phases 03–05.
3. Check return correlation between the two: the point is that they fail at different times.
4. Run both; compare the combined equity curve to each alone.
5. Optional ML detour: reimplement the regression and ANN from Liu's ch. 5/6 (read in Phase 04) yourself (don't copy the sample code, same rule as Bandy), then run it through Phase 05 walk-forward/Monte Carlo before trusting it.

## Milestone

- [ ] A second, uncorrelated strategy running alongside the first — the
      actual test of whether you understand the craft or got lucky once.

**See also:** [signals.md](signals.md)
