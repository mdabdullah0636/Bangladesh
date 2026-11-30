"""Lightweight scaffold integrity checker."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = [
    "pyproject.toml",
    "packages/bangladesh-data/pyproject.toml",
    "packages/bangladesh-sdk/pyproject.toml",
    "packages/bangladesh-data/src/bangladesh_data/__init__.py",
    "packages/bangladesh-sdk/src/bangladesh_sdk/__init__.py",
    ".github/workflows/ci.yml",
    "LICENSE",
]


def main() -> int:
    missing = [path for path in REQUIRED if not (ROOT / path).exists()]
    if missing:
        print("Missing required scaffold files:")
        print("\n".join(f" - {path}" for path in missing))
        return 1
    print(f"Scaffold check passed ({len(REQUIRED)} required paths)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
