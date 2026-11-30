# ADR 0001: Use a hybrid monorepo

- Status: Accepted for initial implementation
- Decision: Keep independently buildable packages in one uv workspace.
- Rationale: Share schemas and tooling while allowing separate PyPI versions.
- Consequence: Release workflows must build and publish packages independently.
