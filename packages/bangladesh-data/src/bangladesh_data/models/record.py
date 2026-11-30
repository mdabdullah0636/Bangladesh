"""Shared dataset record models."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from .base import BangladeshModel
from .localized import LocalizedName
from .provenance import Provenance

RecordStatus = Literal[
    "development",
    "unverified",
    "reviewed",
    "verified",
    "deprecated",
    "archived",
]


class RecordMetadata(BangladeshModel):
    schema_version: str
    dataset_version: str
    status: RecordStatus = "unverified"


class DatasetRecord(BangladeshModel):
    id: str
    type: str
    name: LocalizedName
    parent_id: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    provenance: Provenance
    metadata: RecordMetadata
