"""Dataset metadata models."""

from __future__ import annotations

from pydantic import Field

from .base import BangladeshModel
from .localized import LocalizedName
from .provenance import LicenseInfo, Provenance
from .record import RecordStatus


class DatasetMetadata(BangladeshModel):
    id: str
    name: LocalizedName
    domain: str
    version: str
    status: RecordStatus = "unverified"
    description: str | LocalizedName | None = None
    provenance: Provenance
    license_info: LicenseInfo | None = Field(default=None, alias="license")
    schema_id: str | None = Field(default=None, alias="schema")
    files: list[str] = Field(default_factory=list)
