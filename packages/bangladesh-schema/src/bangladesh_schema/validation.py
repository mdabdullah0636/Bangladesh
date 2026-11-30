"""JSON document validation helpers."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from jsonschema import Draft202012Validator


@dataclass(frozen=True, slots=True)
class ValidationResult:
    valid: bool
    errors: tuple[str, ...] = ()


def validate_document(document: Any, schema: Mapping[str, Any]) -> ValidationResult:
    """Validate a Python JSON value against a JSON Schema document."""
    validator = Draft202012Validator(schema)
    errors = tuple(
        f"{'/'.join(map(str, error.absolute_path)) or '<root>'}: {error.message}"
        for error in sorted(
            validator.iter_errors(document),
            key=lambda e: list(map(str, e.absolute_path)),
        )
    )
    return ValidationResult(valid=not errors, errors=errors)
