"""Typer application and command groups."""

from __future__ import annotations

from pathlib import Path

import typer

from .commands import catalog as catalog_commands
from .commands import data as data_commands
from .commands import info as info_commands
from .commands import search as search_commands

app = typer.Typer(help="Bangladesh data and developer tools", no_args_is_help=True)
data_app = typer.Typer(help="Inspect and validate datasets")
catalog_app = typer.Typer(help="Build dataset catalogs")
app.add_typer(data_app, name="data")
app.add_typer(catalog_app, name="catalog")


@app.command()
def info() -> None:
    """Show workspace country metadata."""
    info_commands.show_info()


@data_app.command("list")
def data_list(
    data_dir: Path | None = typer.Option(None, "--data-dir", help="External dataset directory"),
) -> None:
    """List registered datasets."""
    data_commands.list_datasets(data_dir)


@data_app.command("inspect")
def data_inspect(
    dataset_id: str,
    data_dir: Path | None = typer.Option(None, "--data-dir", help="External dataset directory"),
) -> None:
    """Show metadata for one registered dataset."""
    data_commands.inspect_dataset(dataset_id, data_dir)


@data_app.command("records")
def data_records(
    dataset_id: str,
    data_dir: Path | None = typer.Option(None, "--data-dir", help="External dataset directory"),
    limit: int | None = typer.Option(None, "--limit", "-n", help="Maximum records to print"),
    output_format: str = typer.Option("json", "--format", "-f", help="json or table"),
) -> None:
    """Print records from a registered dataset."""
    data_commands.print_records(
        dataset_id, data_dir, limit=limit, output_format=output_format
    )


@data_app.command("export")
def data_export(
    dataset_id: str,
    output_format: str = typer.Option(..., "--format", "-f", help="json, csv, yaml, geojson, or parquet"),
    output: Path = typer.Option(..., "--output", "-o", help="Output file path"),
    data_dir: Path | None = typer.Option(None, "--data-dir", help="External dataset directory"),
) -> None:
    """Export a registered dataset to a supported file format."""
    data_commands.export_dataset(
        dataset_id, data_dir, output_format=output_format, output=output
    )


@data_app.command("validate")
def data_validate(
    root: Path = typer.Option(Path("datasets"), help="Dataset source directory"),
    output_format: str = typer.Option("text", "--format", "-f", help="text or json"),
    strict: bool = typer.Option(False, "--strict", help="Fail on warnings too"),
) -> None:
    """Validate dataset source directories with catalog rules."""
    data_commands.validate_datasets_command(
        root, output_format=output_format, strict=strict
    )


@catalog_app.command("build")
def catalog_build(
    source: Path = typer.Option(Path("datasets"), help="Dataset source directory"),
    output: Path = typer.Option(Path("build/catalog"), help="Catalog output directory"),
    strict: bool = typer.Option(False, "--strict", help="Fail on validation errors"),
) -> None:
    """Build a normalized catalog from dataset directories."""
    catalog_commands.build(source, output, strict=strict)


@app.command()
def search(
    query: str,
    data_dir: Path | None = typer.Option(None, "--data-dir", help="External dataset directory"),
    records: bool = typer.Option(False, "--records", help="Search dataset records"),
    limit: int = typer.Option(20, "--limit", "-n", help="Maximum results"),
) -> None:
    """Search dataset metadata, or records with --records."""
    search_commands.search(query, data_dir, records=records, limit=limit)
