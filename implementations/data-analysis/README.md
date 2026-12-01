# data-analysis

Python side of the trading system: indicators, signals, backtests and stats.
Reads the price CSVs that trade-plumber writes (folder set by `TRADE_PLUMBER_DATA_DIR`).

```bash
uv sync          # install deps
uv run pytest    # run tests
uv run ruff check    # style, imports
uv run pyright    # types (src and tests; pandas-stubs gives pandas its types)
```

A git pre-commit hook runs all three when a commit touches this folder: `.githooks/pre-commit` at the
repo root. Switch it on once with `git config core.hooksPath .githooks`.
