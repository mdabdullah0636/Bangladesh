"""Dataset directory ingestion."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .exceptions import DatasetIngestionError

JsonObject = dict[str, Any]

_SUPPORTED_SUFFIXES = {".json", ".jsonl", ".ndjson", ".csv", ".geojson", ".xlsx"}
_COMMON_DATA_NAMES = (
    "data.json",
    "records.json",
    "data.jsonl",
    "records.jsonl",
    "data.ndjson",
    "records.ndjson",
    "data.csv",
    "records.csv",
    "data.geojson",
    "records.geojson",
    "data.xlsx",
    "records.xlsx",
)


@dataclass(frozen=True, slots=True)
class IngestedDataset:
    root: Path
    metadata_path: Path
    metadata: JsonObject
    data_path: Path | None
    records: list[JsonObject]


def _as_object(value: Any, context: str) -> JsonObject:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise DatasetIngestionError(f"{context} must be a JSON object")
    return value


def _as_record_list(value: Any, context: str) -> list[JsonObject]:
    if not isinstance(value, list) or not all(
        isinstance(item, dict) and all(isinstance(key, str) for key in item)
        for item in value
    ):
        raise DatasetIngestionError(f"{context} must be a list of JSON objects")
    return value


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DatasetIngestionError(f"{path} contains invalid JSON: {exc}") from exc
    except OSError as exc:
        raise DatasetIngestionError(f"Could not read {path}: {exc}") from exc


def _records_from_payload(payload: Any, context: str) -> list[JsonObject]:
    if isinstance(payload, list):
        return _as_record_list(payload, context)
    if isinstance(payload, dict):
        for key in ("records", "data", "features"):
            value = payload.get(key)
            if isinstance(value, list):
                return _as_record_list(value, f"{context}.{key}")
    raise DatasetIngestionError(f"{context} does not contain a record list")


def _read_json_records(path: Path) -> list[JsonObject]:
    return _records_from_payload(_read_json(path), str(path))


def _read_jsonl_records(path: Path) -> list[JsonObject]:
    records: list[JsonObject] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise DatasetIngestionError(f"Could not read {path}: {exc}") from exc
    for index, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            value = json.loads(line)
        except json.JSONDecodeError as exc:
            raise DatasetIngestionError(
                f"{path}:{index} contains invalid JSON: {exc}"
            ) from exc
        records.append(_as_object(value, f"{path}:{index}"))
    return records


def _read_csv_records(path: Path) -> list[JsonObject]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                return []
            return [
                {str(key): value for key, value in row.items() if key is not None}
                for row in reader
            ]
    except OSError as exc:
        raise DatasetIngestionError(f"Could not read {path}: {exc}") from exc
    except csv.Error as exc:
        raise DatasetIngestionError(f"{path} contains invalid CSV: {exc}") from exc


def _read_geojson_records(path: Path) -> list[JsonObject]:
    payload = _read_json(path)
    if not isinstance(payload, dict):
        raise DatasetIngestionError(f"{path} must contain a GeoJSON object")
    features = payload.get("features")
    if not isinstance(features, list):
        raise DatasetIngestionError(f"{path} does not contain GeoJSON features")
    records: list[JsonObject] = []
    for index, feature in enumerate(features):
        context = f"{path} features[{index}]"
        feature_obj = _as_object(feature, context)
        properties = feature_obj.get("properties", {})
        if not isinstance(properties, dict):
            raise DatasetIngestionError(f"{context}.properties must be an object")
        record = _as_object(properties, f"{context}.properties")
        record = dict(record)
        if "geometry" in feature_obj:
            record.setdefault("geometry", feature_obj.get("geometry"))
        feature_id = feature_obj.get("id")
        if feature_id is not None and "id" not in record:
            record["id"] = feature_id
        records.append(record)
    return records


def _read_xlsx_records(path: Path) -> list[JsonObject]:
    try:
        from openpyxl import load_workbook  # type: ignore[import-untyped]
    except ImportError as exc:
        raise DatasetIngestionError(
            f"{path} requires the optional 'openpyxl' package for XLSX ingestion"
        ) from exc
    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except Exception as exc:
        raise DatasetIngestionError(f"{path} contains invalid XLSX: {exc}") from exc
    try:
        sheet = workbook.worksheets[0] if workbook.worksheets else None
        if sheet is None:
            return []
        rows = sheet.iter_rows(values_only=True)
        try:
            header = next(rows)
        except StopIteration:
            return []
        fields = [str(value) if value is not None else "" for value in header]
        records: list[JsonObject] = []
        for row in rows:
            record: JsonObject = {}
            for field, value in zip(fields, row, strict=False):
                if not field:
                    continue
                record[field] = value
            if record:
                records.append(record)
        return records
    finally:
        workbook.close()


def _read_records(path: Path) -> list[JsonObject]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        return _read_json_records(path)
    if suffix in {".jsonl", ".ndjson"}:
        return _read_jsonl_records(path)
    if suffix == ".csv":
        return _read_csv_records(path)
    if suffix == ".geojson":
        return _read_geojson_records(path)
    if suffix == ".xlsx":
        return _read_xlsx_records(path)
    raise DatasetIngestionError(f"Unsupported dataset file format: {path}")


def _explicit_candidates(dataset_dir: Path, metadata: JsonObject) -> list[Path]:
    candidates: list[Path] = []
    data_value = metadata.get("data")
    if isinstance(data_value, str):
        candidates.append(dataset_dir / data_value)
    files_value = metadata.get("files")
    if isinstance(files_value, list):
        candidates.extend(
            dataset_dir / item for item in files_value if isinstance(item, str)
        )
    return candidates


def _fallback_candidates(dataset_dir: Path) -> list[Path]:
    candidates = [dataset_dir / name for name in _COMMON_DATA_NAMES]
    candidates.extend(
        path
        for path in sorted(dataset_dir.iterdir())
        if path.is_file()
        and path.name != "dataset.json"
        and path.suffix.lower() in _SUPPORTED_SUFFIXES
    )
    return candidates


def _dedupe(paths: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    result: list[Path] = []
    for path in paths:
        resolved = path
        if resolved not in seen:
            seen.add(resolved)
            result.append(resolved)
    return result


def _select_data_paths(dataset_dir: Path, metadata: JsonObject) -> list[Path]:
    explicit = [
        path for path in _dedupe(_explicit_candidates(dataset_dir, metadata)) if path.is_file()
    ]
    if explicit:
        return explicit
    for candidate in _fallback_candidates(dataset_dir):
        if candidate.is_file():
            return [candidate]
    return []


def ingest_dataset(metadata_path: str | Path) -> IngestedDataset:
    """Ingest one dataset directory containing ``dataset.json``."""
    path = Path(metadata_path)
    dataset_dir = path.parent
    metadata = _as_object(_read_json(path), str(path))
    data_paths = _select_data_paths(dataset_dir, metadata)
    records: list[JsonObject] = []
    for data_path in data_paths:
        records.extend(_read_records(data_path))
    return IngestedDataset(
        root=dataset_dir,
        metadata_path=path,
        metadata=metadata,
        data_path=data_paths[0] if data_paths else None,
        records=records,
    )


def ingest_datasets(root: str | Path) -> tuple[list[IngestedDataset], list[JsonObject]]:
    """Ingest all dataset directories and return datasets plus ingestion issues."""
    datasets: list[IngestedDataset] = []
    issues: list[JsonObject] = []
    for metadata_path in sorted(Path(root).rglob("dataset.json")):
        try:
            datasets.append(ingest_dataset(metadata_path))
        except DatasetIngestionError as exc:
            issues.append(
                {
                    "dataset_id": metadata_path.parent.name,
                    "path": metadata_path.as_posix(),
                    "severity": "error",
                    "message": str(exc),
                }
            )
    return datasets, issues
