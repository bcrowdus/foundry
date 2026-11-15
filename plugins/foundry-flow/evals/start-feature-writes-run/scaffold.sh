#!/bin/bash
# A project already set up for the feature flow, with no runs yet.
set -e
git init -q
mkdir -p feature-run/runs
touch feature-run/runs/.gitkeep
cat > CLAUDE.md <<'MD'
# Payroll portal

A web portal where staff see their pay dates and payslips.

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** none; foundry-flow's RULES.md applies as shipped
MD
