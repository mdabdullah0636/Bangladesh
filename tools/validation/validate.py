"""Baseline dataset metadata validation."""

import json
from pathlib import Path


def validate(root: str | Path = "datasets") -> list[str]:
    errors: list[str] = []
    for path in Path(root).rglob("dataset.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not data.get("id"):
                errors.append(f"{path}: missing id")
            if not data.get("provenance"):
                errors.append(f"{path}: missing provenance")
            if "license" not in data:
                errors.append(f"{path}: missing license decision")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{path}: {exc}")
    return errors
