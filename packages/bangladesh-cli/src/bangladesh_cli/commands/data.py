"""Dataset inspection and export commands."""

from __future__ import annotations

import json
from pathlib import Path

import typer
from bangladesh_catalog import ingest_datasets, validate_datasets

from ..runtime import (
    DatasetNotFoundError,
    DatasetValidationError,
    fail,
    get_client,
    localized_name,
)


def list_datasets(data_dir: Path | None) -> None:
    for entry in get_client(data_dir).datasets():
        typer.echo(
            "  ".join(
                str(entry.get(key, ""))
                for key in ("id", "version", "status", "domain")
            )
        )


def inspect_dataset(dataset_id: str, data_dir: Path | None) -> None:
    client = get_client(data_dir)
    entry = next((item for item in client.datasets() if item.get("id") == dataset_id), None)
    if entry is None:
        fail(f"Dataset not found: {dataset_id}")
    typer.echo(json.dumps(entry, ensure_ascii=False, indent=2, sort_keys=True))


def print_records(
    dataset_id: str,
    data_dir: Path | None,
    *,
    limit: int | None,
    output_format: str,
) -> None:
    try:
        records = get_client(data_dir).get_records(dataset_id)
    except (DatasetNotFoundError, DatasetValidationError) as exc:
        fail(str(exc))
    if limit is not None:
        records = records[:limit]
    if output_format == "table":
        for record in records:
            typer.echo(f"{record.get('id', '')}\t{localized_name(record)}")
        return
    if output_format != "json":
        fail(f"Unsupported format: {output_format}")
    typer.echo(json.dumps(records, ensure_ascii=False, indent=2))


def export_dataset(
    dataset_id: str,
    data_dir: Path | None,
    *,
    output_format: str,
    output: Path,
) -> None:
    try:
        path = get_client(data_dir).export_dataset(dataset_id, output_format, output)
    except (DatasetNotFoundError, DatasetValidationError, ValueError) as exc:
        fail(str(exc))
    typer.echo(f"Exported {dataset_id} to {path}")


def validate_datasets_command(
    root: Path, *, output_format: str, strict: bool
) -> None:
    datasets, ingestion_issues = ingest_datasets(root) if root.exists() else ([], [])
    issues = validate_datasets(datasets, ingestion_issues)
    if output_format == "json":
        typer.echo(
            json.dumps([issue.as_dict() for issue in issues], ensure_ascii=False, indent=2)
        )
    else:
        if not issues:
            typer.echo(
                "Dataset validation passed (no authority/licensing verification performed)."
            )
        for issue in issues:
            typer.echo(
                f"{issue.severity}: {issue.dataset_id} {issue.path} {issue.message}",
                err=issue.severity == "error",
            )
    has_error = any(issue.severity == "error" for issue in issues)
    has_warning = any(issue.severity == "warning" for issue in issues)
    if has_error or (strict and has_warning):
        raise typer.Exit(1)
