"""Dataset provenance models."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import AnyUrl, Field

from .base import BangladeshModel


class LicenseInfo(BangladeshModel):
    name: str
    url: AnyUrl | None = None
    redistribution: Literal[
        "allowed", "restricted", "unknown", "not-applicable"
    ] = "unknown"


class Provenance(BangladeshModel):
    source: str
    source_url: AnyUrl | None = None
    retrieved_at: datetime | None = None
    verified_at: datetime | None = None
    license_info: LicenseInfo | None = Field(default=None, alias="license")
