"""Asynchronous resource implementations."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from bangladesh_data import DatasetNotFoundError, DatasetValidationError

if TYPE_CHECKING:
    from ..async_client import AsyncBangladesh

_GEO_DATASETS = {
    "divisions": ("bd.geography.divisions", "/v1/divisions"),
    "districts": ("bd.geography.districts", "/v1/districts"),
    "upazilas": ("bd.geography.upazilas", "/v1/upazilas"),
    "unions": ("bd.geography.unions", "/v1/unions"),
}


class AsyncCountryResource:
    def __init__(self, client: AsyncBangladesh) -> None:
        self._client = client

    async def get(self) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            return self._client._data.country()
        return await self._client._get("/v1/country")


class AsyncGeographyResource:
    def __init__(self, client: AsyncBangladesh) -> None:
        self._client = client

    def _offline_records(self, kind: str) -> list[dict[str, Any]]:
        dataset_id, _ = _GEO_DATASETS[kind]
        assert self._client._data is not None
        if not self._client._data.registry.contains(dataset_id):
            return []
        return self._client._data.get_records(dataset_id)

    async def _records(self, kind: str) -> Any:
        if self._client.config.offline:
            return self._offline_records(kind)
        _, path = _GEO_DATASETS[kind]
        return await self._client._get(path)

    @staticmethod
    def _filter(
        records: list[dict[str, Any]], parent: str | None
    ) -> list[dict[str, Any]]:
        if parent is None:
            return records
        return [record for record in records if record.get("parent_id") == parent]

    async def divisions(self) -> Any:
        return await self._records("divisions")

    async def districts(self, division: str | None = None) -> Any:
        if self._client.config.offline:
            return self._filter(self._offline_records("districts"), division)
        params = {"division": division} if division else None
        return await self._client._get("/v1/districts", params=params)

    async def upazilas(self, district: str | None = None) -> Any:
        if self._client.config.offline:
            return self._filter(self._offline_records("upazilas"), district)
        params = {"district": district} if district else None
        return await self._client._get("/v1/upazilas", params=params)

    async def unions(self, upazila: str | None = None) -> Any:
        if self._client.config.offline:
            return self._filter(self._offline_records("unions"), upazila)
        params = {"upazila": upazila} if upazila else None
        return await self._client._get("/v1/unions", params=params)


class AsyncDataResource:
    def __init__(self, client: AsyncBangladesh) -> None:
        self._client = client

    async def datasets(self) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            return self._client._data.datasets()
        return await self._client._get("/v1/datasets")

    async def records(self, dataset_id: str) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            if not self._client._data.registry.contains(dataset_id):
                return []
            return self._client._data.get_records(dataset_id)
        return await self._client._get(f"/v1/datasets/{dataset_id}/records")

    async def inspect(self, dataset_id: str) -> Any:
        if self._client.config.offline:
            assert self._client._data is not None
            for entry in self._client._data.datasets():
                if entry.get("id") == dataset_id:
                    return entry
            return None
        return await self._client._get(f"/v1/datasets/{dataset_id}")


class AsyncPostalResource:
    def __init__(self, client: AsyncBangladesh) -> None:
        self._client = client
        self._dataset_ids = ("bd.postal.codes", "bd.postal.offices")

    def _offline_records(self) -> list[dict[str, Any]]:
        assert self._client._data is not None
        records: list[dict[str, Any]] = []
        for dataset_id in self._dataset_ids:
            if self._client._data.registry.contains(dataset_id):
                records.extend(self._client._data.get_records(dataset_id))
        return records

    async def lookup(self, postal_code: str) -> Any:
        if self._client.config.offline:
            for record in self._offline_records():
                if postal_code in {
                    str(record.get("id")),
                    str(record.get("code")),
                    str(record.get("postal_code")),
                }:
                    return record
            return None
        return await self._client._get(f"/v1/postal-codes/{postal_code}")


class AsyncSearchResource:
    def __init__(self, client: AsyncBangladesh) -> None:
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

    async def search(self, query: str, **params: Any) -> Any:
        if self._client.config.offline:
            needle = query.casefold()
            return [
                record
                for record in self._offline_records()
                if needle in json.dumps(record, ensure_ascii=False).casefold()
            ]
        request_params = {"q": query, **params}
        return await self._client._get("/v1/search", params=request_params)
