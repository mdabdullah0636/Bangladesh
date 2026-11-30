"""Search command."""

from __future__ import annotations

from pathlib import Path

import typer
from bangladesh_search import search_records

from ..runtime import DatasetNotFoundError, DatasetValidationError, get_client


def search(
    query: str,
    data_dir: Path | None,
    *,
    records: bool,
    limit: int,
) -> None:
    client = get_client(data_dir)
    if not records:
        results = search_records(
            client.datasets(), query, fields=("id", "name", "domain", "version")
        )
        for result in results[:limit]:
            typer.echo(str(result.get("id", "")))
        return

    matches: list[dict[str, object]] = []
    for entry in client.datasets():
        dataset_id = entry.get("id")
        if not isinstance(dataset_id, str):
            continue
        try:
            dataset_records = client.get_records(dataset_id)
        except (DatasetNotFoundError, DatasetValidationError) as exc:
            typer.echo(f"warning: {exc}", err=True)
            continue
        matches.extend(
            {**record, "dataset_id": dataset_id}
            for record in search_records(
                dataset_records,
                query,
                fields=("id", "code", "parent_id", "type", "name"),
            )
        )
        if len(matches) >= limit:
            break
    for record in matches[:limit]:
        typer.echo(f"{record.get('dataset_id', '')}\t{record.get('id', '')}")
