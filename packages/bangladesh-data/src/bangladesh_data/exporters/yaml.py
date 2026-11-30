"""YAML export adapter."""

from __future__ import annotations

from pathlib import Path

from ..core.dataset import JsonObject
from .common import write_text


def export_yaml(records: list[JsonObject], destination: str | Path) -> Path:
    """Export records as YAML using the optional ``yaml`` extra."""
    try:
        import yaml
    except ImportError as exc:
        raise ImportError(
            "YAML export requires the 'yaml' optional dependency: "
            "install bangladesh-data[yaml]"
        ) from exc
    content = yaml.safe_dump(
        records, allow_unicode=True, sort_keys=False, default_flow_style=False
    )
    return write_text(Path(destination), content)
