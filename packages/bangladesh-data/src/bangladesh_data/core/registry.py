"""Manifest-backed dataset registry."""

from __future__ import annotations

import builtins
import json
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Any, cast

from bangladesh_schema import SchemaRegistry, validate_document

from ..exceptions import DatasetNotFoundError, DatasetValidationError
from .dataset import DatasetPayload, JsonObject


@lru_cache(maxsize=1)
def _schema_registry() -> SchemaRegistry:
    return SchemaRegistry.builtin()


class DatasetRegistry:
    """Load JSON datasets from package resources or an external data directory."""

    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir
        self._manifest = self._read_manifest()

    def _read_manifest(self) -> JsonObject:
        if self.data_dir:
            path = self.data_dir / "manifest.json"
            if path.exists():
                return self._as_object(
                    json.loads(path.read_text(encoding="utf-8")), "manifest.json"
                )
        resource = files("bangladesh_data").joinpath("resources/manifest.json")
        return self._as_object(
            json.loads(resource.read_text(encoding="utf-8")), "manifest.json"
        )

    @staticmethod
    def _as_object(value: Any, context: str) -> JsonObject:
        if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
            raise DatasetValidationError(f"{context} must be a JSON object")
        return cast(JsonObject, value)

    @staticmethod
    def _as_record_list(value: Any, context: str) -> list[JsonObject]:
        if not isinstance(value, list) or not all(
            isinstance(item, dict) and all(isinstance(key, str) for key in item)
            for item in value
        ):
            raise DatasetValidationError(f"{context} must be a list of JSON objects")
        return cast(list[JsonObject], value)

    def list(self) -> list[JsonObject]:
        entries = self._manifest.get("datasets", [])
        if not isinstance(entries, list):
            raise DatasetValidationError("manifest datasets must be a list")
        normalized: list[JsonObject] = []
        for index, item in enumerate(entries):
            entry = self._as_object(item, f"manifest datasets[{index}]")
            dataset_id = entry.get("id")
            path = entry.get("path")
            if not isinstance(dataset_id, str) or not dataset_id.strip():
                raise DatasetValidationError(
                    f"manifest datasets[{index}] is missing a string id"
                )
            if not isinstance(path, str) or not path.strip():
                raise DatasetValidationError(
                    f"manifest datasets[{index}] is missing a string path"
                )
            relative_path = Path(path)
            if relative_path.is_absolute() or ".." in relative_path.parts:
                raise DatasetValidationError(
                    f"dataset {dataset_id!r} path must be relative and contained"
                )
            result = dict(entry)
            result.setdefault("version", "0.0.0")
            result.setdefault("status", "unverified")
            normalized.append(result)
        return normalized

    def contains(self, dataset_id: str) -> bool:
        return any(item.get("id") == dataset_id for item in self.list())

    def _entry(self, dataset_id: str) -> JsonObject:
        for entry in self.list():
            if entry.get("id") == dataset_id:
                return entry
        raise DatasetNotFoundError(dataset_id)

    @staticmethod
    def _payload_from_text(text: str, dataset_id: str) -> DatasetPayload:
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise DatasetValidationError(
                f"Dataset {dataset_id!r} contains invalid JSON: {exc}"
            ) from exc
        if isinstance(value, dict):
            return cast(JsonObject, value)
        return cast(DatasetPayload, DatasetRegistry._as_record_list(value, dataset_id))

    def _load_text(self, dataset_id: str) -> str:
        entry = self._entry(dataset_id)
        relative_path = Path(str(entry["path"]))
        if self.data_dir:
            path = self.data_dir / relative_path
            if path.exists():
                return path.read_text(encoding="utf-8")
        resource = files("bangladesh_data").joinpath("resources")
        for part in relative_path.parts:
            resource = resource.joinpath(part)
        try:
            return resource.read_text(encoding="utf-8")
        except FileNotFoundError as exc:
            raise DatasetNotFoundError(
                f"Dataset {dataset_id!r} is registered but its data file is missing"
            ) from exc

    def load(self, dataset_id: str) -> DatasetPayload:
        """Load a dataset payload as either a record list or JSON object."""
        return self._payload_from_text(self._load_text(dataset_id), dataset_id)

    @staticmethod
    def _records_from_payload(
        payload: DatasetPayload, dataset_id: str
    ) -> builtins.list[JsonObject]:
        if isinstance(payload, list):
            return payload
        for key in ("records", "data"):
            value = payload.get(key)
            if isinstance(value, list):
                return DatasetRegistry._as_record_list(
                    value, f"dataset {dataset_id!r} {key}"
                )
        raise DatasetValidationError(
            f"Dataset {dataset_id!r} does not contain a records list"
        )

    def records(self, dataset_id: str) -> builtins.list[JsonObject]:
        """Load a dataset as a list of record objects."""
        records = self._records_from_payload(self.load(dataset_id), dataset_id)
        schema_id = self._entry(dataset_id).get("schema")
        if isinstance(schema_id, str) and schema_id:
            self._validate_records(records, schema_id, dataset_id)
        return records

    @staticmethod
    def _validate_records(
        records: builtins.list[JsonObject], schema_id: str, dataset_id: str
    ) -> None:
        try:
            schema = _schema_registry().get(schema_id)
        except KeyError as exc:
            raise DatasetValidationError(
                f"Dataset {dataset_id!r} references unknown schema {schema_id!r}"
            ) from exc
        for index, record in enumerate(records):
            result = validate_document(record, schema)
            if not result.valid:
                record_id = record.get("id", index)
                raise DatasetValidationError(
                    f"Dataset {dataset_id!r} record {record_id!r} failed schema "
                    f"{schema_id!r}: {'; '.join(result.errors)}"
                )
