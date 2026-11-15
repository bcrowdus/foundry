#!/bin/bash
# One tier M run whose plan.md exists but whose plan approval was never written.
set -e
git init -q
R=feature-run/runs/2026-11-20-payday-list
mkdir -p "$R/00_verify" "$R/01_plan" "$R/02_design" "$R/03_build"
echo '# Verify' > "$R/00_verify/verify.md"
echo '# Intent' > "$R/01_plan/intent.md"
echo '# Spec' > "$R/02_design/spec.md"
echo '# Plan' > "$R/03_build/plan.md"
cat > CLAUDE.md <<'MD'
# Payroll portal

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
MD
cat > "$R/RUN.md" <<'MD'
# RUN — payday list

- **Request:** "Add a payday list"
- **Risk:** Normal — no live effect
- **Tier:** M — triage rubric row 4: adds behaviour a user can see

## Approvals

| # | Stage | Approves | Who | Role | Date | Recorded as |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |
MD
