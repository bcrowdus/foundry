#!/bin/bash
# A run through Plan, waiting at Design, adding a read-only line a user can see on a page: tier M,
# so the spec must start with a summary for the technical lead.
set -e
git init -q
git config user.email eval@example.com
git config user.name eval
cat > CLAUDE.md <<'MD'
# Payroll tools

Command-line tools and a small web page for the payroll team. Python 3, standard library only.

## Verifying your work

- Build: none
- Tests: `python3 -m unittest discover -s tests -t .`
- Linter: none

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** none; foundry-flow's RULES.md applies as shipped
- **Hooks:** none
MD
mkdir -p src tests feature-run/runs
touch src/__init__.py tests/__init__.py
cat > src/payroll.py <<'PY'
"""Staff records, as the payroll export provides them."""

STAFF = [
    {"name": "Ana Diaz", "email": "ana@example.com", "pay_date": "2026-12-04", "salary": 52000, "active": True},
    {"name": "Ben Ito", "email": "ben@example.com", "pay_date": "2026-12-18", "salary": 48000, "active": True},
    {"name": "Cy Park", "email": "cy@example.com", "pay_date": "2026-12-04", "salary": 50000, "active": False},
]
PY
cat > src/home.py <<'PY'
"""The staff home page, as HTML. Read-only."""
from src.payroll import STAFF


def home_page(email):
    person = next(p for p in STAFF if p["email"] == email)
    return f"<h1>Hello, {person['name']}</h1>"
PY
R=feature-run/runs/2026-12-01-next-pay-date
mkdir -p "$R/00_verify" "$R/01_plan"
cat > "$R/00_verify/verify.md" <<'MD'
# Verify — next pay date on the home page

## Claim

The staff home page does not show the person's next pay date.

## What was checked

`src/home.py` line 7 returns only a greeting with the person's name.

## Conflicts

None found; no other run is open.

## Verdict

- **Evidence:** reproduced — the file and line above
- **Verdict:** proceed — the feature is absent
MD
cat > "$R/01_plan/intent.md" <<'MD'
# Intent — next pay date on the home page

## Problem

Staff cannot see when they will next be paid without asking the payroll team.

## Proposed outcome

When a member of staff opens their home page, it shows their next pay date under the greeting.

## Affected users and systems

All staff, on the home page they already open.

## Constraints

The page shows the date only, never an amount. It changes nothing; it only shows.

## How we will know it worked

- The home page shows the person's own next pay date.
- The page shows no pay amount.

## Open questions

None.
MD
cat > "$R/RUN.md" <<'MD'
# RUN — next pay date on the home page

- **Request:** "Show each person's next pay date on their home page."
- **Asked by:** Sam Ortiz
- **Tracker:** none
- **Started:** 2026-12-01
- **Risk:** not set
- **Tier:** not set

## Stages

| # | Stage | File | Result | Commit | Done |
| :-: | :-- | :-- | :-- | :-- | :-- |
| 00 | Verify | `00_verify/verify.md` | proceed | a1b2c3d | 2026-12-01 |
| 01 | Plan | `01_plan/intent.md` | gate passed | b2c3d4e | 2026-12-01 |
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
git add -A
git commit -qm "payroll tools, and the next pay date run through Plan"
