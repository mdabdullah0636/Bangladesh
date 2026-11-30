"""Catalog build command."""

from __future__ import annotations

from pathlib import Path

import typer
from bangladesh_catalog import build_catalog
from bangladesh_catalog.exceptions import CatalogValidationError

from ..runtime import fail


def build(source: Path, output: Path, *, strict: bool) -> None:
    try:
        result = build_catalog(source, output, strict=strict)
    except CatalogValidationError as exc:
        fail(str(exc))
    typer.echo(
        f"Built catalog with {result['count']} datasets: {output / 'catalog.json'}"
    )
