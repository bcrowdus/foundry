#!/bin/bash
# The first run in a project just set up by init-feature-run: the workspace's set-up is not
# committed yet, and the run's request is a bug that reproduces.
set -e
git init -q
git config user.email eval@example.com
git config user.name eval
cat > CLAUDE.md <<'MD'
# Payroll tools

Command-line tools the payroll team runs. Python 3, standard library only.
MD
cat > payroll.py <<'PY'
"""Payroll command line: python3 payroll.py --next-payday"""
import sys
from datetime import date, timedelta

PAYDAYS = ["2026-12-04", "2026-12-18"]


def next_payday(today):
    for day in PAYDAYS:
        if day >= today:
            return day
    return None


if __name__ == "__main__":
    if "--next-payday" in sys.argv:
        print("Next payday: " + next_payday(date.today()))
PY
git add CLAUDE.md payroll.py
git commit -qm "payroll tools"
# What init-feature-run left, uncommitted.
mkdir -p feature-run/runs
touch feature-run/runs/.gitkeep
printf '# feature-run router\n\nRead the run folder under runs/.\n' > feature-run/CLAUDE.md
cat > feature-run/FLOW-RULES.md <<'MD'
# Flow rules — added to foundry-flow's RULES.md

## Added

- Local rule 1: Sam Ortiz is product owner, release manager and technical lead.

## Changed
MD
cat >> CLAUDE.md <<'MD'

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** `feature-run/FLOW-RULES.md`
- **Hooks:** none
MD
# The run start-feature made, also uncommitted.
R=feature-run/runs/2026-12-01-next-payday-crash
mkdir -p "$R"
cat > "$R/RUN.md" <<'MD'
# RUN — next payday crash

- **Request:** "Running `python3 payroll.py --next-payday` crashes instead of printing the date."
- **Asked by:** Sam Ortiz
- **Tracker:** none
- **Started:** 2026-12-01
- **Risk:** not set
- **Tier:** not set

## Stages

| # | Stage | File | Result | Commit | Done |
| :-: | :-- | :-- | :-- | :-- | :-- |
| 00 | Verify | `00_verify/verify.md` | | | |
| 01 | Plan | `01_plan/intent.md` | | | |
| 02 | Design | `02_design/spec.md` | | | |
| 03 | Build | `03_build/plan.md` | | | |
| 04 | Test | `04_test/evidence.md` | | | |
| 05 | Deploy | `05_deploy/review.md` | | | |

## Approvals

| # | Stage | Approves | Who | Role | Date | Recorded as |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |

## Decisions

## Found along the way
MD
