"""Offline-first Bangladesh reference data."""

from .client import BangladeshData
from .core.dataset import DatasetPayload, JsonObject
from .exceptions import DatasetNotFoundError, DatasetValidationError
from .models import (
    AdministrativeRecord,
    Country,
    DatasetMetadata,
    DatasetRecord,
    LocalizedName,
    Provenance,
    RecordMetadata,
)
from .version import __version__

__all__ = [
    "AdministrativeRecord",
    "BangladeshData",
    "Country",
    "DatasetMetadata",
    "DatasetNotFoundError",
    "DatasetPayload",
    "DatasetRecord",
    "DatasetValidationError",
    "JsonObject",
    "LocalizedName",
    "Provenance",
    "RecordMetadata",
    "__version__",
]
