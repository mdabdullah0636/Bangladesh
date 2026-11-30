"""GeoJSON export adapter."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..core.dataset import JsonObject
from .common import write_text


def _geometry(record: JsonObject) -> dict[str, Any] | None:
    geometry = record.get("geometry")
    if isinstance(geometry, dict) and {"type", "coordinates"} <= set(geometry):
        return geometry
    return None


def export_geojson(records: list[JsonObject], destination: str | Path) -> Path:
    """Export records with GeoJSON geometry as a FeatureCollection."""
    features = []
    for record in records:
        properties = {key: value for key, value in record.items() if key != "geometry"}
        feature: dict[str, Any] = {
            "type": "Feature",
            "properties": properties,
            "geometry": _geometry(record),
        }
        if record.get("id") is not None:
            feature["id"] = record["id"]
        features.append(feature)
    payload = {"type": "FeatureCollection", "features": features}
    return write_text(
        Path(destination),
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
    )
