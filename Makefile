.PHONY: bootstrap test lint format typecheck reuse check build clean

bootstrap:
	uv lock
	uv sync --all-packages --all-groups

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run ruff format .

typecheck:
	uv run mypy --config-file .config/mypy.ini packages/*/src

reuse:
	uv run reuse lint

check: lint test reuse

build:
	uv build --all-packages

clean:
	rm -rf .venv .pytest_cache .ruff_cache .mypy_cache .coverage htmlcov dist build
