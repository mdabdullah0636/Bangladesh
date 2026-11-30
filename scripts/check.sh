#!/usr/bin/env bash
set -Eeuo pipefail

uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run mypy --config-file .config/mypy.ini packages/bangladesh-schema/src packages/bangladesh-data/src packages/bangladesh-sdk/src
uv run reuse lint
