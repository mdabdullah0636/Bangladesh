"""SDK configuration."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class SDKConfig:
    base_url: str | None = None
    language: str = "bn-BD"
    offline: bool = True
    timeout: float = 10.0
    data_dir: str | None = None
    api_key: str | None = None

    def __post_init__(self) -> None:
        if self.timeout <= 0:
            raise ValueError("timeout must be greater than zero")
        if not self.offline and not self.base_url:
            raise ValueError("base_url is required when offline=False")
