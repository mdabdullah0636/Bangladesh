"""Info command implementation."""

from __future__ import annotations

import typer
from bangladesh_data import BangladeshData


def show_info() -> None:
    country = BangladeshData().country()
    typer.echo(f"{country.name_en} / {country.name_bn} ({country.code})")
