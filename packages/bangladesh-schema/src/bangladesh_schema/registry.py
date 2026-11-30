"""Registry for schemas that are explicitly loaded by callers."""

from __future__ import annotations

import json
from collections.abc import Mapping
from importlib.resources import files
from typing import Any

from jsonschema import Draft202012Validator


class SchemaRegistry:
    """Small in-memory schema registry keyed by stable schema ID."""

    def __init__(self, schemas: Mapping[str, Mapping[str, Any]] | None = None) -> None:
        self._schemas: dict[str, Mapping[str, Any]] = dict(schemas or {})

    @classmethod
    def builtin(cls) -> SchemaRegistry:
        """Load and validate the JSON Schemas packaged with bangladesh-schema."""
        registry = cls()
        schema_dir = files("bangladesh_schema").joinpath("schemas")
        for resource in sorted(schema_dir.iterdir(), key=lambda item: item.name):
            if not resource.name.endswith(".schema.json"):
                continue
            schema = json.loads(resource.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            schema_id = resource.name.removesuffix(".schema.json")
            registry.register(schema_id, schema)
            schema_urn = schema.get("$id")
            if isinstance(schema_urn, str):
                registry.register(schema_urn, schema)
        return registry

    def register(self, schema_id: str, schema: Mapping[str, Any]) -> None:
        if not schema_id.strip():
            raise ValueError("schema_id must not be empty")
        Draft202012Validator.check_schema(dict(schema))
        self._schemas[schema_id] = schema

    def get(self, schema_id: str) -> Mapping[str, Any]:
        try:
            return self._schemas[schema_id]
        except KeyError as exc:
            raise KeyError(f"Unknown schema: {schema_id}") from exc

    def ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._schemas))
