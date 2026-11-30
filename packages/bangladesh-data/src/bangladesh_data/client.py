"""Public data access facade."""

from __future__ import annotations

from pathlib import Path

from .config import DataConfig
from .constants import COUNTRY_CODE_ALPHA2
from .core.dataset import DatasetPayload, JsonObject
from .core.registry import DatasetRegistry
from .exporters import (
    export_csv,
    export_geojson,
    export_json,
    export_parquet,
    export_yaml,
)
from .models.country import Country


class BangladeshData:
    """Access bundled and user-provided Bangladesh datasets.

    The scaffold intentionally ships no unverified administrative records.
    Add licensed datasets to the package resources and register them in the
    manifest before exposing them through domain methods.
    """

    def __init__(self, language: str = "bn-BD", data_dir: str | None = None) -> None:
        from pathlib import Path

        self.config = DataConfig(
            language=language, data_dir=Path(data_dir) if data_dir else None
        )
        self.registry = DatasetRegistry(self.config.data_dir)

    def country(self) -> Country:
        """Return basic country identity metadata."""
        if self.config.language in {"bn", "bn-BD"}:
            name = "বাংলাদেশ"
        else:
            name = "Bangladesh"
        return Country(
            id="BD",
            code=COUNTRY_CODE_ALPHA2,
            name=name,
            name_bn="বাংলাদেশ",
            name_en="Bangladesh",
            locale=self.config.language,
        )

    def datasets(self) -> list[JsonObject]:
        """List dataset metadata entries currently registered."""
        return self.registry.list()

    def get_dataset(self, dataset_id: str) -> DatasetPayload:
        """Load a dataset by its stable ID."""
        return self.registry.load(dataset_id)

    def get_records(self, dataset_id: str) -> list[JsonObject]:
        """Load a dataset as a list of record objects."""
        return self.registry.records(dataset_id)

    def export_dataset(
        self, dataset_id: str, output_format: str, destination: str | Path
    ) -> Path:
        """Export a registered record dataset to a supported file format."""
        records = self.get_records(dataset_id)
        exporters = {
            "json": export_json,
            "csv": export_csv,
            "yaml": export_yaml,
            "geojson": export_geojson,
            "parquet": export_parquet,
        }
        try:
            exporter = exporters[output_format]
        except KeyError as exc:
            raise ValueError(f"Unsupported export format: {output_format}") from exc
        return exporter(records, destination)

    def get_divisions(self) -> list[JsonObject]:
        """Return divisions, or an empty list while the dataset is not installed."""
        dataset_id = "bd.geography.divisions"
        if not self.registry.contains(dataset_id):
            return []
        return self.get_records(dataset_id)

    def get_districts(self, division: str | None = None) -> list[JsonObject]:
        """Return districts, optionally filtered by division ID/code."""
        dataset_id = "bd.geography.districts"
        if not self.registry.contains(dataset_id):
            return []
        records = self.get_records(dataset_id)
        if division is None:
            return records
        return [record for record in records if record.get("parent_id") == division]
