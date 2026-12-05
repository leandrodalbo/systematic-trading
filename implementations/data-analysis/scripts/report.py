"""Shared pieces for the system scripts: keep finished bars, print summaries side by side."""

from dataclasses import asdict

import pandas as pd

from data_analysis.domain.summary import Summary

_PERCENT_SUFFIX = "_percent"
_RATIO_FIELDS = frozenset({"car_mdd"})
_MONEY_FORMAT = "{:,.0f}"
_RATIO_FORMAT = "{:.2f}"


def finished(bars: pd.DataFrame) -> pd.DataFrame:
    """Drops today's bar: it is still moving."""
    return bars[bars.index < pd.Timestamp.today().normalize()]


def print_summaries(header: str, summaries: dict[str, Summary]) -> None:
    """The header, then one column per run."""
    print_table(header, {label: asdict(summary) for label, summary in summaries.items()})


def print_table(header: str, columns: dict[str, dict[str, float | None]]) -> None:
    """The header, then one column per run: each column maps a row name to its value."""
    print(header)
    table = pd.DataFrame({
        label: {name: _format(name, value) for name, value in column.items()}
        for label, column in columns.items()
    })
    print(table.to_string())


def _format(name: str, value: float | None) -> str:
    """% values and ratios with 2 decimals, money and counts with none; `None` stays `None`."""
    if value is None:
        return str(value)
    if name.endswith(_PERCENT_SUFFIX) or name in _RATIO_FIELDS:
        return _RATIO_FORMAT.format(value)
    return _MONEY_FORMAT.format(value)
