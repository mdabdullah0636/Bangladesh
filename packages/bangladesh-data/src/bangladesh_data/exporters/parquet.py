"""Parquet export adapter."""

from __future__ import annotations

from pathlib import Path

from ..core.dataset import JsonObject
from .common import flatten_records


def export_parquet(records: list[JsonObject], destination: str | Path) -> Path:
    """Export flattened records as Parquet using the optional ``parquet`` extra."""
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ImportError(
            "Parquet export requires the 'parquet' optional dependency: "
            "install bangladesh-data[parquet]"
        ) from exc
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = flatten_records(records)
    table = pa.Table.from_pylist(rows) if rows else pa.table({})
    pq.write_table(table, path)
    return path
