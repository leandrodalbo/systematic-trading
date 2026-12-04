from pathlib import Path

from data_analysis.core.constants import LOWEST_PERCENT, PERCENT


class DataDirNotSetError(RuntimeError):
    def __init__(self, env_var: str):
        super().__init__(f"{env_var} is not set. Point it at the trade-plumber data folder.")


class BarsFileNotFoundError(FileNotFoundError):
    def __init__(self, path: Path):
        super().__init__(f"No bars file at {path}. Run a trade-plumber update for this symbol first.")


class SystemWithoutRulesError(ValueError):
    def __init__(self, system: str):
        super().__init__(f'System "{system}" needs at least one entry rule and one exit rule.')


class RiskToleranceError(ValueError):
    def __init__(self):
        super().__init__(f"Drawdown limit and certainty must be from {LOWEST_PERCENT} to {PERCENT} (75, not 0.75).")
