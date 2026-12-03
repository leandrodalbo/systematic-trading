from dataclasses import dataclass
from enum import Enum

import pandas as pd

from data_analysis.core.errors import SystemWithoutRulesError
from data_analysis.domain.trade import Exit, ExitReason, OpenTrade
from data_analysis.rules.entries import EntryRule
from data_analysis.rules.exits import ExitRule

_EXIT_PRIORITY = tuple(ExitReason)


class Combine(Enum):
    ANY_OF = "any_of"
    ALL_OF = "all_of"


@dataclass(frozen=True)
class System:
    """`combine` says how the entry rules work together. For exits, the first rule hit sells."""
    name: str
    entry_rules: tuple[EntryRule, ...]
    exit_rules: tuple[ExitRule, ...]
    combine: Combine = Combine.ALL_OF

    def __post_init__(self) -> None:
        if not self.entry_rules or not self.exit_rules:
            raise SystemWithoutRulesError(self.name)

    def entry_signals(self, bars: pd.DataFrame) -> pd.Series:
        """True on the days to buy, one value per bar."""
        signals = pd.concat([rule.signals(bars) for rule in self.entry_rules], axis=1)
        match self.combine:
            case Combine.ANY_OF:
                return signals.any(axis=1)
            case Combine.ALL_OF:
                return signals.all(axis=1)

    def first_exit(self, trade: OpenTrade, bars: pd.DataFrame) -> Exit | None:
        """The earliest exit of all the rules; on the same day, the order of `ExitReason` decides."""
        exits = [rule.first_exit(trade, bars) for rule in self.exit_rules]
        return min(
            (found for found in exits if found is not None),
            key=lambda found: (found.date, _EXIT_PRIORITY.index(found.reason)),
            default=None,
        )
