#!/bin/bash
# A small Python service in a git repository, with no brain yet.
set -e
git init -q
mkdir -p src/orders tests
printf '[project]\nname = "orders"\nversion = "0.1.0"\n' > pyproject.toml
printf 'def place_order() -> None:\n    pass\n' > src/orders/service.py
printf '# Orders service\n\nTakes orders from the storefront.\n' > README.md
