#!/bin/bash
# A project with three planted defects: two Python Standards blocks, a role
# agent that lists Grep and lacks disallowedTools: Skill, and a brain whose
# raw/local/ is not gitignored.
set -e
git init -q
mkdir -p .claude/agents raw/local wiki archive src tests
printf 'secret\n' > raw/local/keys.md
printf '[project]\nname = "svc"\nversion = "0.1.0"\n' > pyproject.toml
cat > CLAUDE.md <<'MD'
## Foundry Configuration

- Roles: architect

## Brain

- **`<brain-root>`:** `.`
- **Brain schema:** 5

## Python Standards

### Rubric layers in force

| Layer | Source | Path |
|---|---|---|
| L0 universal | plugin | — |

## Python Standards

### Rubric layers in force

| Layer | Source | Path |
|---|---|---|
| L0 universal | plugin | — |
| L1 python-fastapi | plugin | — |
MD
cat > .claude/agents/architect.md <<'MD'
---
name: architect
description: Plans work items.
tools: Read, Grep, Bash, Write
skills:
  - foundry-sdlc:architect
---

Plan the work item.
MD
