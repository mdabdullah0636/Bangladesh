"""Administrative geography models."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import Field

from .record import DatasetRecord

AdministrativeType = Literal[
    "country",
    "division",
    "district",
    "upazila",
    "municipality",
    "ward",
    "union",
    "village",
    "thana",
]


class AdministrativeRecord(DatasetRecord):
    type: AdministrativeType
    code: str
    level: int = Field(ge=0, le=8)
    parent_id: str | None = None
    geometry: dict[str, Any] | None = None
