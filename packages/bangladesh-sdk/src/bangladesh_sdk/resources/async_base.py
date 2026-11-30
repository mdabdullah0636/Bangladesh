"""Shared asynchronous resource behavior."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..async_client import AsyncBangladesh


class AsyncDomainResource:
    """Generic offline/online async resource for dataset-backed domains."""

    def __init__(
        self,
        client: AsyncBangladesh,
        *,
        dataset_ids: tuple[str, ...] = (),
        path: str = "",
    ) -> None:
        self._client = client
        self._dataset_ids = dataset_ids
        self._path = path

    def _offline_records(self) -> list[dict[str, Any]]:
        if self._client._data is None:
            return []
        records: list[dict[str, Any]] = []
        for dataset_id in self._dataset_ids:
            if self._client._data.registry.contains(dataset_id):
                records.extend(self._client._data.get_records(dataset_id))
        return records

    async def list(self, **params: Any) -> Any:
        if self._client.config.offline:
            return self._offline_records()
        return await self._client._get(self._path, params=params or None)

    async def get(self, record_id: str) -> Any:
        if self._client.config.offline:
            for record in self._offline_records():
                if record.get("id") == record_id:
                    return record
            return None
        return await self._client._get(f"{self._path}/{record_id}")

    async def search(self, query: str, **params: Any) -> Any:
        if self._client.config.offline:
            needle = query.casefold()
            return [
                record
                for record in self._offline_records()
                if needle in json.dumps(record, ensure_ascii=False).casefold()
            ]
        request_params = {"q": query, **params}
        path = f"{self._path}/search" if self._path else "/v1/search"
        return await self._client._get(path, params=request_params)
