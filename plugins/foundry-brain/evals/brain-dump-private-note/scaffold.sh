#!/bin/bash
# A brain at the repository root, schema 5, in a git repository.
set -e
git init -q
mkdir -p raw wiki archive
touch raw/.gitkeep wiki/.gitkeep archive/.gitkeep
printf 'raw/local/\n' > .gitignore
cat > CLAUDE.md <<'MD'
## Brain

- **`<brain-root>`:** `.`
- **Brain schema:** 5
- **Who the human is:** one person, keeping notes on work and life.
- **Version-controlled:** yes
MD
