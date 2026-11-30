"""Localized name model."""

from __future__ import annotations

from pydantic import ConfigDict, field_validator, model_validator

from ..localization.normalize import normalize_text
from .base import BangladeshModel


class LocalizedName(BangladeshModel):
    bn: str | None = None
    en: str | None = None
    model_config = ConfigDict(extra="forbid")

    @field_validator("bn", "en")
    @classmethod
    def _normalize(cls, value: str | None) -> str | None:
        return normalize_text(value) if value is not None else value

    @model_validator(mode="after")
    def _require_one_language(self) -> LocalizedName:
        if self.bn is None and self.en is None:
            raise ValueError("LocalizedName requires at least one language")
        return self
