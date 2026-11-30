"""Catalog validation for metadata, records, duplicates, and hierarchy."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from bangladesh_schema import SchemaRegistry, validate_document

from .ingestion import IngestedDataset, JsonObject


@dataclass(frozen=True, slots=True)
class ValidationIssue:
    dataset_id: str
    path: str
    severity: str
    message: str

    def as_dict(self) -> JsonObject:
        return {
            "dataset_id": self.dataset_id,
            "path": self.path,
            "severity": self.severity,
            "message": self.message,
        }


@lru_cache(maxsize=1)
def _schema_registry() -> SchemaRegistry:
    return SchemaRegistry.builtin()


def _dataset_id(dataset: IngestedDataset) -> str:
    value = dataset.metadata.get("id")
    return value if isinstance(value, str) and value else dataset.root.name


def _record_id(record: JsonObject, index: int) -> str:
    value = record.get("id")
    return str(value) if value is not None else f"record[{index}]"


def validate_metadata(dataset: IngestedDataset) -> list[ValidationIssue]:
    dataset_id = _dataset_id(dataset)
    result = validate_document(dataset.metadata, _schema_registry().get("dataset"))
    if result.valid:
        return []
    return [
        ValidationIssue(
            dataset_id=dataset_id,
            path=dataset.metadata_path.as_posix(),
            severity="error",
            message=f"dataset metadata: {'; '.join(result.errors)}",
        )
    ]


def validate_records(dataset: IngestedDataset) -> list[ValidationIssue]:
    dataset_id = _dataset_id(dataset)
    schema_value = dataset.metadata.get("schema")
    if not dataset.records:
        return []
    if not isinstance(schema_value, str) or not schema_value:
        return [
            ValidationIssue(
                dataset_id=dataset_id,
                path=dataset.metadata_path.as_posix(),
                severity="warning",
                message="dataset has records but no schema is declared",
            )
        ]
    try:
        schema = _schema_registry().get(schema_value)
    except KeyError:
        return [
            ValidationIssue(
                dataset_id=dataset_id,
                path=dataset.metadata_path.as_posix(),
                severity="error",
                message=f"unknown schema {schema_value!r}",
            )
        ]
    issues: list[ValidationIssue] = []
    for index, record in enumerate(dataset.records):
        result = validate_document(record, schema)
        if not result.valid:
            issues.append(
                ValidationIssue(
                    dataset_id=dataset_id,
                    path=dataset.metadata_path.as_posix(),
                    severity="error",
                    message=(
                        f"record {_record_id(record, index)} failed schema "
                        f"{schema_value!r}: {'; '.join(result.errors)}"
                    ),
                )
            )
    return issues


def validate_uniqueness(datasets: list[IngestedDataset]) -> list[ValidationIssue]:
    seen: dict[str, str] = {}
    issues: list[ValidationIssue] = []
    for dataset in datasets:
        dataset_id = _dataset_id(dataset)
        for record in dataset.records:
            record_id = record.get("id")
            if not isinstance(record_id, str) or not record_id:
                continue
            if record_id in seen:
                issues.append(
                    ValidationIssue(
                        dataset_id=dataset_id,
                        path=dataset.metadata_path.as_posix(),
                        severity="error",
                        message=(
                            f"duplicate record id {record_id!r}; "
                            f"also used by {seen[record_id]!r}"
                        ),
                    )
                )
            else:
                seen[record_id] = dataset_id
    return issues


def validate_hierarchy(datasets: list[IngestedDataset]) -> list[ValidationIssue]:
    ids = {
        record["id"]
        for dataset in datasets
        for record in dataset.records
        if isinstance(record.get("id"), str)
    }
    issues: list[ValidationIssue] = []
    for dataset in datasets:
        dataset_id = _dataset_id(dataset)
        for index, record in enumerate(dataset.records):
            parent_id = record.get("parent_id")
            if not isinstance(parent_id, str) or not parent_id or parent_id == "BD":
                continue
            if parent_id not in ids:
                issues.append(
                    ValidationIssue(
                        dataset_id=dataset_id,
                        path=dataset.metadata_path.as_posix(),
                        severity="warning",
                        message=(
                            f"record {_record_id(record, index)} references missing "
                            f"parent_id {parent_id!r}"
                        ),
                    )
                )
    return issues


def validate_datasets(
    datasets: list[IngestedDataset], ingestion_issues: list[JsonObject] | None = None
) -> list[ValidationIssue]:
    """Validate all ingested datasets and return deterministic issues."""
    issues: list[ValidationIssue] = []
    for issue in ingestion_issues or []:
        issues.append(
            ValidationIssue(
                dataset_id=str(issue.get("dataset_id", "")),
                path=str(issue.get("path", "")),
                severity=str(issue.get("severity", "error")),
                message=str(issue.get("message", "")),
            )
        )
    for dataset in datasets:
        issues.extend(validate_metadata(dataset))
        issues.extend(validate_records(dataset))
    issues.extend(validate_uniqueness(datasets))
    issues.extend(validate_hierarchy(datasets))
    return sorted(
        issues,
        key=lambda issue: (issue.dataset_id, issue.path, issue.severity, issue.message),
    )
