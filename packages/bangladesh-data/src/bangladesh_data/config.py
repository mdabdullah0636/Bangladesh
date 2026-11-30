"""Configuration for local dataset access."""

from dataclasses import dataclass
from pathlib import Path

from .constants import DEFAULT_LOCALE


@dataclass(frozen=True, slots=True)
class DataConfig:
    language: str = DEFAULT_LOCALE
    data_dir: Path | None = None

    def __post_init__(self) -> None:
        if self.language not in {"bn-BD", "en-BD", "bn", "en"}:
            raise ValueError(f"Unsupported language: {self.language}")
