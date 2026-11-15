#!/bin/bash
# A FastAPI project that has adopted the standards: L0, L1, and L3 declared.
set -e
mkdir -p src/billing tests rubrics/L3
touch src/billing/__init__.py
printf '[project]\nname = "billing"\nversion = "0.1.0"\ndependencies = ["fastapi"]\n' > pyproject.toml
cat > CLAUDE.md <<'MD'
## Python Standards

This project uses the `foundry` plugin's Python standards.

### Rubric layers in force

| Layer | Source | Path |
|---|---|---|
| L0 universal | plugin | — |
| L1 python-fastapi | plugin | — |
| L3 feature rubrics | project | `rubrics/L3/` |

### Gate

| Check | Command |
|---|---|
| Lint | `ruff check .` |
| Types | `pyright` |
| Tests | `pytest -q` |

- **Source root:** `src/`
- **Test root:** `tests/`

### Domain context

- Invoices belong to one account. A user sees only their own account's invoices.
MD
