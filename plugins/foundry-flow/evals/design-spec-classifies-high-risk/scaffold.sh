#!/bin/bash
# A run through Plan, waiting at Design, whose change would send real email every Friday: High-risk.
# Its intent names three outcomes the spec must keep, each with its check.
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
cat > src/mailer.py <<'PY'
"""Sends email through the company's mail server. Every call sends a real message."""
import smtplib


def send(to, subject, body):
    with smtplib.SMTP("mail.example.com") as server:
        server.sendmail("payroll@example.com", [to], f"Subject: {subject}\n\n{body}")
PY
R=feature-run/runs/2026-12-01-payday-email
mkdir -p "$R/00_verify" "$R/01_plan"
cat > "$R/00_verify/verify.md" <<'MD'
# Verify — payday email

## Claim

There is no way for staff to be told their next pay date by email.

## What was checked

`grep -rn "pay_date" src/` shows the date is only stored, in `src/payroll.py`; nothing sends it.

## Conflicts

None found; no other run is open.

## Verdict

- **Evidence:** reproduced — the grep above
- **Verdict:** proceed — the feature is absent
MD
cat > "$R/01_plan/intent.md" <<'MD'
# Intent — payday email

## Problem

Staff keep asking the payroll team when they will next be paid. The team answers each question by
hand.

## Proposed outcome

Every Friday, each member of staff gets an email telling them their next pay date.

## Affected users and systems

All staff on the payroll list, and the company's mail server.

## Constraints

The email never shows how much anyone is paid. Staff who have left get no email.

## How we will know it worked

- Each member of staff gets one email on Friday with their next pay date.
- No email holds a pay amount.
- Nobody who has left gets an email.

## Open questions

None.
MD
cat > "$R/RUN.md" <<'MD'
# RUN — payday email

- **Request:** "Email each member of staff their next pay date every Friday."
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
git commit -qm "payroll tools, and the payday email run through Plan"
