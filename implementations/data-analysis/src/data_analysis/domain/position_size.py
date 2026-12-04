from dataclasses import dataclass


@dataclass(frozen=True)
class PositionSize:
    """The part of the account to put in each trade, and the CAR25 at that size. `None` without trades;
    0 when every size is too risky. Every % is a percent number: 5.0 is 5%."""

    account_percent: float | None
    car25_percent: float | None
