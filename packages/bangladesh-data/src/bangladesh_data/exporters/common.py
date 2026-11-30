"""Shared helpers for dataset exporters."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..core.dataset import JsonObject


def _flatten_value(value: Any, prefix: str, output: dict[str, Any]) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            child_key = f"{prefix}.{key}" if prefix else str(key)
            _flatten_value(item, child_key, output)
        return
    if isinstance(value, list):
        output[prefix] = json.dumps(value, ensure_ascii=False)
        return
    output[prefix] = value


def flatten_record(record: JsonObject, prefix: str = "") -> dict[str, Any]:
    """Flatten nested record fields into dot-separated scalar values."""
    output: dict[str, Any] = {}
    for key, value in record.items():
        field = f"{prefix}.{key}" if prefix else str(key)
        _flatten_value(value, field, output)
    return output


def flatten_records(records: list[JsonObject]) -> list[dict[str, Any]]:
    """Flatten records and return rows with deterministic key order."""
    rows = [flatten_record(record) for record in records]
    keys = sorted({key for row in rows for key in row})
    return [{key: row.get(key, "") for key in keys} for row in rows]


def write_text(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path
