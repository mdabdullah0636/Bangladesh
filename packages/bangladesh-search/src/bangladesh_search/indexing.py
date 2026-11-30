"""Search index construction and querying."""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Any

from .matching import DEFAULT_FIELDS, score_record
from .ranking import rank_scored


class SearchIndex:
    """In-memory inverted-style index over normalized record fields."""

    def __init__(
        self,
        records: Iterable[dict[str, Any]],
        *,
        fields: Sequence[str] = DEFAULT_FIELDS,
    ) -> None:
        self._records = [dict(record) for record in records]
        self._fields = tuple(fields)

    @property
    def fields(self) -> tuple[str, ...]:
        return self._fields

    def __len__(self) -> int:
        return len(self._records)

    def search(self, query: str, *, limit: int | None = None) -> list[dict[str, Any]]:
        scored = [
            (record, score_record(record, query, fields=self._fields), index)
            for index, record in enumerate(self._records)
        ]
        scored = [item for item in scored if item[1] > 0]
        ranked = rank_scored(scored)
        return ranked if limit is None else ranked[:limit]


def build_index(
    records: Iterable[dict[str, Any]],
    *,
    fields: Sequence[str] = DEFAULT_FIELDS,
) -> SearchIndex:
    return SearchIndex(records, fields=fields)
