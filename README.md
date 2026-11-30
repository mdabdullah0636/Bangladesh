# বাংলাদেশ · Bangladesh

**Bangladesh Open Data & Developer Ecosystem** — a Python monorepo for
bilingual Bangladesh reference data, dataset tooling, SDKs, APIs, and CLI tools.

> This repository is an implementation scaffold. It does not claim to contain
> a complete or authoritative Bangladesh national database. Dataset directories
> start empty until source rights, provenance, and data quality are reviewed.

## Foundation packages

| Distribution | Import | Purpose |
|---|---|---|
| `bangladesh-schema` | `bangladesh_schema` | Shared dataset contracts and validation |
| `bangladesh-data` | `bangladesh_data` | Offline-first data access |
| `bangladesh-sdk` | `bangladesh_sdk` | Synchronous and asynchronous API clients |

Additional workspace packages provide catalog generation, CLI, search, and API
foundations. Each package has its own `pyproject.toml` and can be built
independently.

## Requirements

- Python 3.10 or newer
- [uv](https://docs.astral.sh/uv/) for workspace development

## Quick start

```bash
git clone https://github.com/<organization>/bangladesh.git
cd bangladesh
uv lock
uv sync --all-packages --all-groups
uv run pytest
uv run bangladesh --help
```

Try the data package:

```python
from bangladesh_data import BangladeshData

bd = BangladeshData(language="bn-BD")
print(bd.country().name)  # বাংলাদেশ
print(bd.datasets())  # [] until datasets are added and registered
```

Try the SDK:

```python
from bangladesh_sdk import Bangladesh

bd = Bangladesh(offline=True, language="bn-BD")
print(bd.country.get())
print(bd.geo.divisions())  # empty until verified data is added
```

## Workspace commands

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy packages/bangladesh-data/src packages/bangladesh-sdk/src
uv run reuse lint
uv build --package bangladesh-data
uv build --package bangladesh-sdk
```

## Dataset policy

Every published dataset must include a stable dataset ID, schema version,
source attribution, retrieval/verification metadata, and a documented license
or redistribution permission. Government-operated does not automatically mean
freely redistributable. See [dataset governance](docs/data-governance/licensing.md).

## Localization

The default locale is `bn-BD`; `en-BD` is also supported by the model layer.
Text is UTF-8 and normalized to Unicode NFC. Documentation and rendered
interfaces should use **Noto Sans Bengali** with appropriate fallback fonts.
Font binaries are not bundled in this repository; use a properly licensed
font distribution or a hosted font stylesheet in the application.

## License

Project software is MIT licensed. Dataset and third-party material licensing
is determined independently for each dataset. See `LICENSES/` and the dataset
manifest metadata.
