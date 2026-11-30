"""Service layer between API routes and dataset access."""

from __future__ import annotations

from pathlib import Path

from bangladesh_data import (
    BangladeshData,
    DatasetNotFoundError,
    DatasetValidationError,
    JsonObject,
)
from bangladesh_search import search_records

_GEOGRAPHY_DATASETS = {
    "divisions": "bd.geography.divisions",
    "districts": "bd.geography.districts",
    "upazilas": "bd.geography.upazilas",
    "unions": "bd.geography.unions",
}

_DOMAIN_DATASETS = {
    "address/records": "bd.address.records",
    "education/institutions": "bd.education.institutions",
    "government/organizations": "bd.government.organizations",
    "healthcare/facilities": "bd.healthcare.facilities",
    "transport/routes": "bd.transport.routes",
    "transport/stops": "bd.transport.stops",
}


def _lang_key(lang: str) -> str:
    return "bn" if lang.lower().startswith("bn") else "en"


def _localized(record: JsonObject, lang: str) -> JsonObject:
    result = dict(record)
    name = record.get("name")
    if isinstance(name, dict):
        key = _lang_key(lang)
        result["name_en"] = name.get("en")
        result["name_bn"] = name.get("bn")
        display = name.get(key) or name.get("en") or name.get("bn")
        if isinstance(display, str):
            result["display_name"] = display
    return result


def _page(records: list[JsonObject], limit: int, offset: int) -> list[JsonObject]:
    return records[offset : offset + limit]


class DataService:
    """Expose registry-backed datasets through a small typed facade."""

    def __init__(
        self, data_dir: str | Path | None = None, language: str = "bn-BD"
    ) -> None:
        self._data_dir = data_dir
        self._language = language
        self._client = BangladeshData(
            language=language, data_dir=str(data_dir) if data_dir else None
        )

    @property
    def data_dir(self) -> str | Path | None:
        return self._data_dir

    def country(self, language: str | None = None) -> JsonObject:
        client = BangladeshData(
            language=language or self._language,
            data_dir=str(self._data_dir) if self._data_dir else None,
        )
        return client.country().model_dump()

    def datasets(self) -> list[JsonObject]:
        return self._client.datasets()

    def dataset_ids(self) -> set[str]:
        return {
            str(entry["id"])
            for entry in self.datasets()
            if isinstance(entry.get("id"), str)
        }

    def has_dataset(self, dataset_id: str) -> bool:
        return dataset_id in self.dataset_ids()

    def get_dataset(self, dataset_id: str) -> JsonObject:
        if not self.has_dataset(dataset_id):
            raise DatasetNotFoundError(dataset_id)
        payload = self._client.get_dataset(dataset_id)
        if isinstance(payload, dict):
            return payload
        return {"records": payload}

    def records(
        self,
        dataset_id: str,
        *,
        lang: str = "en",
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[JsonObject], int]:
        if not self.has_dataset(dataset_id):
            raise DatasetNotFoundError(dataset_id)
        records = [
            _localized(record, lang) for record in self._client.get_records(dataset_id)
        ]
        return _page(records, limit, offset), len(records)

    def geography_kinds(self) -> set[str]:
        return set(_GEOGRAPHY_DATASETS)

    def geography(
        self,
        kind: str,
        *,
        parent_id: str | None = None,
        lang: str = "en",
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[JsonObject], int]:
        dataset_id = _GEOGRAPHY_DATASETS.get(kind)
        if dataset_id is None or not self.has_dataset(dataset_id):
            return [], 0
        records = [
            _localized(record, lang) for record in self._client.get_records(dataset_id)
        ]
        if parent_id is not None:
            records = [
                record for record in records if record.get("parent_id") == parent_id
            ]
        return _page(records, limit, offset), len(records)

    def postal_codes(
        self, *, lang: str = "en", limit: int = 100, offset: int = 0
    ) -> tuple[list[JsonObject], int]:
        dataset_id = "bd.postal.codes"
        if not self.has_dataset(dataset_id):
            return [], 0
        return self.records(dataset_id, lang=lang, limit=limit, offset=offset)

    def domain_kinds(self) -> set[str]:
        return set(_DOMAIN_DATASETS)

    def domain(
        self,
        kind: str,
        *,
        parent_id: str | None = None,
        status: str | None = None,
        lang: str = "en",
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[JsonObject], int]:
        dataset_id = _DOMAIN_DATASETS.get(kind)
        if dataset_id is None:
            raise DatasetNotFoundError(kind)
        if not self.has_dataset(dataset_id):
            return [], 0
        records = [
            _localized(record, lang) for record in self._client.get_records(dataset_id)
        ]
        if parent_id is not None:
            records = [
                record for record in records if record.get("parent_id") == parent_id
            ]
        if status is not None:
            records = [
                record
                for record in records
                if isinstance(record.get("metadata"), dict)
                and record["metadata"].get("status") == status
            ]
        return _page(records, limit, offset), len(records)

    def search(
        self,
        query: str,
        *,
        dataset_id: str | None = None,
        lang: str = "en",
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[JsonObject], int]:
        if dataset_id is not None:
            if not self.has_dataset(dataset_id):
                raise DatasetNotFoundError(dataset_id)
            source_ids = [dataset_id]
        else:
            source_ids = sorted(self.dataset_ids())

        matches: list[JsonObject] = []
        for source_id in source_ids:
            try:
                records = self._client.get_records(source_id)
            except (DatasetNotFoundError, DatasetValidationError):
                continue
            for record in search_records(
                [_localized(item, lang) for item in records],
                query,
                fields=("id", "code", "parent_id", "type", "name_en", "name_bn"),
            ):
                matches.append({**record, "dataset_id": source_id})
        total = len(matches)
        return _page(matches, limit, offset), total
