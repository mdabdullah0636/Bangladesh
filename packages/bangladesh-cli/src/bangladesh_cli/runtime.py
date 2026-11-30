"""Shared CLI runtime helpers."""

from __future__ import annotations

from pathlib import Path
from typing import NoReturn

import typer
from bangladesh_data import (
    BangladeshData,
    DatasetNotFoundError,
    DatasetValidationError,
    JsonObject,
)


def get_client(data_dir: Path | None) -> BangladeshData:
    return BangladeshData(data_dir=str(data_dir) if data_dir else None)


def fail(message: str) -> NoReturn:
    typer.echo(message, err=True)
    raise typer.Exit(1)


def localized_name(record: JsonObject) -> str:
    name = record.get("name")
    if isinstance(name, dict):
        for key in ("en", "bn"):
            value = name.get(key)
            if isinstance(value, str) and value:
                return value
    return str(record.get("id", ""))


__all__ = [
    "DatasetNotFoundError",
    "DatasetValidationError",
    "JsonObject",
    "fail",
    "get_client",
    "localized_name",
]
