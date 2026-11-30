"""Unified dataset search resource."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from bangladesh_data import DatasetNotFoundError, DatasetValidationError

if TYPE_CHECKING:
    from ..client import Bangladesh


class SearchResource:
    def __init__(self, client: Bangladesh) -> None:
        self._client = client

    def _offline_records(self) -> list[dict[str, Any]]:
        assert self._client._data is not None
        records: list[dict[str, Any]] = []
        for entry in self._client._data.datasets():
            dataset_id = entry.get("id")
            if not isinstance(dataset_id, str):
                continue
            try:
                records.extend(self._client._data.get_records(dataset_id))
            except (DatasetNotFoundError, DatasetValidationError):
                continue
        return records

    def search(self, query: str, **params: Any) -> Any:
        if self._client.config.offline:
            needle = query.casefold()
            results = []
            for record in self._offline_records():
                if needle in json.dumps(record, ensure_ascii=False).casefold():
                    results.append(record)
            return results
        request_params = {"q": query, **params}
        return self._client._get("/v1/search", params=request_params)
