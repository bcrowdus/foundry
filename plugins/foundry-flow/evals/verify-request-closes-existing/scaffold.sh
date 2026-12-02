#!/bin/bash
# A project set up and committed, whose one run asks for a feature that already exists.
set -e
git init -q
git config user.email eval@example.com
git config user.name eval
cat > payroll.py <<'PY'
"""Payroll command line.

  python3 payroll.py --next-payday    print the next pay date
"""
import sys
from datetime import date

PAYDAYS = ["2026-12-04", "2026-12-18", "2027-01-01"]


def next_payday(today):
    for day in PAYDAYS:
        if date.fromisoformat(day) >= today:
            return day
    return None


if __name__ == "__main__":
    if "--next-payday" in sys.argv:
        print("Next payday: " + str(next_payday(date.today())))
    else:
        print(__doc__)
PY
mkdir -p feature-run/runs
touch feature-run/runs/.gitkeep
printf '# feature-run router\n\nRead the run folder under runs/.\n' > feature-run/CLAUDE.md
cat > CLAUDE.md <<'MD'
# Payroll tools

Command-line tools the payroll team runs. Python 3, standard library only.

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** none; foundry-flow's RULES.md applies as shipped
- **Hooks:** none
MD
git add -A
git commit -qm "payroll tools, set up for the feature flow"
R=feature-run/runs/2026-12-01-next-payday-command
mkdir -p "$R"
cat > "$R/RUN.md" <<'MD'
# RUN — next payday command

- **Request:** "Add a way for the payroll team to see the next pay date from the command line."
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
