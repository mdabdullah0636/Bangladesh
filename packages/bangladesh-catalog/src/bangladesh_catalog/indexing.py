"""Search index generation for catalog records."""

from __future__ import annotations

from pathlib import Path

from .ingestion import IngestedDataset, JsonObject


def _dataset_id(dataset: IngestedDataset) -> str:
    value = dataset.metadata.get("id")
    return value if isinstance(value, str) and value else dataset.root.name


def _catalog_path(metadata_path: Path, source_root: Path | None) -> str:
    if source_root is None:
        return metadata_path.as_posix()
    try:
        return metadata_path.relative_to(source_root).as_posix()
    except ValueError:
        return metadata_path.as_posix()


def _localized_name(record: JsonObject) -> tuple[str | None, str | None]:
    name = record.get("name")
    if isinstance(name, dict):
        bn = name.get("bn")
        en = name.get("en")
        return (
            bn if isinstance(bn, str) else None,
            en if isinstance(en, str) else None,
        )
    if isinstance(name, str):
        return None, name
    return None, None


def _index_record(
    dataset: IngestedDataset,
    record: JsonObject,
    data_path: str,
    catalog_path: str,
) -> JsonObject:
    name_bn, name_en = _localized_name(record)
    metadata = record.get("metadata")
    status = metadata.get("status") if isinstance(metadata, dict) else None
    return {
        "dataset_id": _dataset_id(dataset),
        "id": record.get("id"),
        "type": record.get("type"),
        "code": record.get("code"),
        "parent_id": record.get("parent_id"),
        "name_bn": name_bn,
        "name_en": name_en,
        "status": status,
        "data_path": data_path,
        "catalog_path": catalog_path,
    }


def build_index(
    datasets: list[IngestedDataset],
    data_paths: dict[str, str],
    source_root: Path | None = None,
) -> list[JsonObject]:
    """Build deterministic flattened index records for all datasets."""
    entries: list[JsonObject] = []
    for dataset in sorted(datasets, key=_dataset_id):
        dataset_id = _dataset_id(dataset)
        data_path = data_paths.get(dataset_id, "")
        catalog_path = _catalog_path(dataset.metadata_path, source_root)
        for record in sorted(
            dataset.records,
            key=lambda item: str(item.get("id", "")),
        ):
            entries.append(_index_record(dataset, record, data_path, catalog_path))
    return entries
