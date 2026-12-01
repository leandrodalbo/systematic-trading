from dataclasses import dataclass
from enum import Enum, StrEnum
from typing import Self

import pandas as pd


class AssetClass(Enum):
    STOCK = "stocks"
    CRYPTO = "crypto"


class MarketDirection(Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"


class Since(Enum):
    CLOSE = "close"
    HIGH = "high"
    LOW = "low"


class BarColumn(StrEnum):
    OPEN = "open"
    HIGH = "high"
    LOW = "low"
    CLOSE = "close"


@dataclass(frozen=True)
class Bar:
    """One daily bar, with plain float prices."""
    open: float
    high: float
    low: float
    close: float

    @classmethod
    def all_from(cls, bars: pd.DataFrame) -> list[Self]:
        """Each row of a bars table as a `Bar`, in the table's order."""
        columns = (bars[column].to_numpy(dtype=float) for column in BarColumn)
        return [cls(*prices) for prices in zip(*columns)]


class Cross(Enum):
    GOLDEN = "golden"
    DEATH = "death"


@dataclass(frozen=True)
class LastCross:
    date: pd.Timestamp
    kind: Cross
