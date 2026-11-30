"""Dataset metadata and payload types."""

from dataclasses import dataclass
from typing import Any

JsonObject = dict[str, Any]
DatasetPayload = list[JsonObject] | JsonObject


@dataclass(frozen=True, slots=True)
class DatasetInfo:
    id: str
    version: str
    path: str
    status: str = "unverified"
