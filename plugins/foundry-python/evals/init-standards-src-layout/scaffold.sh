#!/bin/bash
# A src-layout project (package "ops" under src/) that has not adopted the
# standards. Its layout differs from the template's example "app" folder.
set -e
git init -q
mkdir -p src/ops tests
touch src/ops/__init__.py
printf 'def run() -> int:\n    return 0\n' > src/ops/jobs.py
printf 'from ops.jobs import run\n\n\ndef test_run() -> None:\n    assert run() == 0\n' > tests/test_jobs.py
printf '[project]\nname = "ops"\nversion = "0.1.0"\nrequires-python = ">=3.12"\n' > pyproject.toml
