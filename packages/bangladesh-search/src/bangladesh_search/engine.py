"""Deterministic bilingual record search."""

from collections.abc import Iterable, Sequence
from typing import Any

from .indexing import SearchIndex
from .matching import DEFAULT_FIELDS


def search_records(
    records: Iterable[dict[str, Any]],
    query: str,
    *,
    fields: Sequence[str] = DEFAULT_FIELDS,
) -> list[dict[str, Any]]:
    """Search records and return matches ordered by relevance."""
    return SearchIndex(records, fields=fields).search(query)
