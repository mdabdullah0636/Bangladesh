"""Deterministic dataset normalization helpers."""

from __future__ import annotations

import unicodedata
from typing import Any, cast

from .ingestion import IngestedDataset, JsonObject


def normalize_text(value: str) -> str:
    """Return NFC-normalized text without translating it."""
    return unicodedata.normalize("NFC", value)


def normalize_value(value: Any) -> Any:
    """Recursively normalize strings inside JSON-compatible values."""
    if isinstance(value, str):
        return normalize_text(value)
    if isinstance(value, list):
        return [normalize_value(item) for item in value]
    if isinstance(value, dict):
        return {
            str(key): normalize_value(item)
            for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))
        }
    return value


def normalize_record(record: JsonObject) -> JsonObject:
    return cast(JsonObject, normalize_value(record))


def normalize_dataset(dataset: IngestedDataset) -> IngestedDataset:
    """Return a dataset with NFC-normalized metadata and records."""
    return IngestedDataset(
        root=dataset.root,
        metadata_path=dataset.metadata_path,
        metadata=cast(JsonObject, normalize_value(dataset.metadata)),
        data_path=dataset.data_path,
        records=[normalize_record(record) for record in dataset.records],
    )
