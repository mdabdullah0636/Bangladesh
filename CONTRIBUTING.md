# Contributing

Thanks for helping build the Bangladesh ecosystem.

## Development setup

```bash
uv sync --all-packages --all-groups
uv run pre-commit install
```

## Contribution rules

1. Keep package boundaries and dependency direction intact.
2. Add tests for public behavior and bug fixes.
3. Preserve original Bengali and English names; do not infer translations.
4. Normalize comparison/search text with Unicode NFC without silently
   modifying source records.
5. Every dataset change must include provenance, schema validation, licensing
   status, and an appropriate changelog entry.
6. Never commit personal or sensitive identity data.
7. Do not label data `verified` without a traceable, appropriate source review.

## Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run pytest
uv run reuse lint
```

For dataset changes, also run `uv run bangladesh data validate`.
