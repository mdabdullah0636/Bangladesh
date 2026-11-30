"""Deterministic dataset catalog builder."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .exceptions import CatalogValidationError
from .indexing import build_index
from .ingestion import IngestedDataset, ingest_datasets
from .normalization import normalize_dataset
from .validation import validate_datasets

JsonObject = dict[str, Any]


def _canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _checksum(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _dataset_id(dataset: IngestedDataset) -> str:
    value = dataset.metadata.get("id")
    if isinstance(value, str) and value:
        return value
    return dataset.root.name


def _data_filename(dataset_id: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", dataset_id).strip("._")
    return f"{safe or 'dataset'}.json"


def _catalog_path(dataset: IngestedDataset, source_root: Path) -> str:
    try:
        return dataset.metadata_path.relative_to(source_root).as_posix()
    except ValueError:
        return dataset.metadata_path.as_posix()


def _catalog_entry(
    dataset: IngestedDataset,
    source_root: Path,
    data_path: str,
    checksum: str,
    issue_count: int,
) -> JsonObject:
    dataset_id = _dataset_id(dataset)
    entry = dict(dataset.metadata)
    entry.update(
        {
            "id": dataset_id,
            "catalog_path": _catalog_path(dataset, source_root),
            "data_path": data_path,
            "record_count": len(dataset.records),
            "checksum": checksum,
            "validation_issue_count": issue_count,
        }
    )
    entry.setdefault("version", "0.0.0")
    entry.setdefault("status", "unverified")
    return entry


def _manifest_entry(entry: JsonObject, data_path: str, checksum: str) -> JsonObject:
    result: JsonObject = {
        "id": entry["id"],
        "path": data_path,
        "format": "json",
        "version": entry.get("version", "0.0.0"),
        "status": entry.get("status", "unverified"),
        "license": entry.get("license"),
        "checksum": checksum,
    }
    if entry.get("domain") is not None:
        result["domain"] = entry["domain"]
    if entry.get("schema") is not None:
        result["schema"] = entry["schema"]
    return result


def build_catalog(
    source: str | Path, output: str | Path, *, strict: bool = False
) -> dict[str, Any]:
    """Discover, normalize, validate, index, and export dataset catalogs."""
    source_path = Path(source)
    output_path = Path(output)
    datasets, ingestion_issues = (
        ingest_datasets(source_path) if source_path.exists() else ([], [])
    )
    normalized = [normalize_dataset(dataset) for dataset in datasets]
    issues = validate_datasets(normalized, ingestion_issues)
    if strict and any(issue.severity == "error" for issue in issues):
        raise CatalogValidationError(
            "Catalog validation failed: "
            + "; ".join(issue.message for issue in issues if issue.severity == "error")
        )

    output_path.mkdir(parents=True, exist_ok=True)
    data_dir = output_path / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    data_paths: dict[str, str] = {}
    checksums: dict[str, str] = {}
    for dataset in normalized:
        dataset_id = _dataset_id(dataset)
        relative_data_path = f"data/{_data_filename(dataset_id)}"
        data_paths[dataset_id] = relative_data_path
        checksums[dataset_id] = _checksum(dataset.records)
        _write_json(data_dir / Path(relative_data_path).name, dataset.records)

    issue_counts: dict[str, int] = {}
    for issue in issues:
        issue_counts[issue.dataset_id] = issue_counts.get(issue.dataset_id, 0) + 1

    entries = [
        _catalog_entry(
            dataset,
            source_path,
            data_paths[_dataset_id(dataset)],
            checksums[_dataset_id(dataset)],
            issue_counts.get(_dataset_id(dataset), 0),
        )
        for dataset in normalized
    ]
    entries.sort(key=lambda item: str(item.get("id", "")))

    index_records = build_index(normalized, data_paths, source_path)
    manifest_datasets = [
        _manifest_entry(entry, str(entry["data_path"]), str(entry["checksum"]))
        for entry in entries
    ]
    issue_dicts = [issue.as_dict() for issue in issues]

    catalog = {
        "catalog_version": "2.0.0",
        "schema": "urn:bangladesh:schema:manifest:1.0.0",
        "dataset_count": len(entries),
        "record_count": len(index_records),
        "issue_count": len(issue_dicts),
        "datasets": entries,
        "issues": issue_dicts,
        "count": len(entries),
    }
    index = {
        "index_version": "1.0.0",
        "record_count": len(index_records),
        "records": index_records,
    }
    manifest = {
        "manifest_version": "2.0.0",
        "schema": "urn:bangladesh:schema:manifest:1.0.0",
        "datasets": manifest_datasets,
    }

    _write_json(output_path / "catalog.json", catalog)
    _write_json(output_path / "index.json", index)
    _write_json(output_path / "manifest.json", manifest)
    return catalog
