#!/usr/bin/env bash
set -Eeuo pipefail

if ! command -v uv >/dev/null 2>&1; then
  echo "error: uv is required (https://docs.astral.sh/uv/)" >&2
  exit 1
fi

uv lock
uv sync --all-packages --all-groups
uv run pre-commit install

echo "Bangladesh workspace is ready. Run: uv run pytest"
