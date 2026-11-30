"""Dataset discovery helpers."""

from pathlib import Path


def discover_metadata(root: str | Path) -> list[Path]:
    return sorted(Path(root).rglob("dataset.json"))
