"""CSV export adapter."""

from __future__ import annotations

import csv
import io
from pathlib import Path

from ..core.dataset import JsonObject
from .common import flatten_records, write_text


def export_csv(records: list[JsonObject], destination: str | Path) -> Path:
    """Export records as UTF-8 CSV with flattened nested fields."""
    rows = flatten_records(records)
    if not rows:
        return write_text(Path(destination), "")
    fieldnames = list(rows[0])
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    return write_text(Path(destination), buffer.getvalue())
