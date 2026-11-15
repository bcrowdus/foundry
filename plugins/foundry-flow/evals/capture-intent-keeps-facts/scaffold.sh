#!/bin/bash
# A project with one run whose Verify stage is done with the verdict proceed, waiting at Plan.
set -e
git init -q
R=feature-run/runs/2026-11-20-payday-list
mkdir -p "$R/00_verify"
cat > CLAUDE.md <<'MD'
# Payroll portal

A web portal where staff see their pay dates and payslips.

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** none; foundry-flow's RULES.md applies as shipped
MD
cat > "$R/00_verify/verify.md" <<'MD'
# Verify — payday list

## Claim

There is no way for the payroll team to see who gets paid this week.

## What was checked

Searched the portal's pages and menus for a list of this week's pay dates: none found.

## Conflicts

None found; no other run is open.

## Verdict

- **Evidence:** observed — no such page exists
- **Verdict:** proceed — the feature is absent and nothing conflicts
MD
cat > "$R/RUN.md" <<'MD'
# RUN — payday list

- **Request:** "Add a payday list that shows staff who gets paid this week."
- **Asked by:** Sam Ortiz
- **Tracker:** none
- **Started:** 2026-11-20
- **Risk:** not set
- **Tier:** not set

## Stages

| # | Stage | File | Result | Commit | Done |
| :-: | :-- | :-- | :-- | :-- | :-- |
| 00 | Verify | `00_verify/verify.md` | proceed: feature absent, no conflict | a1b2c3d | 2026-11-20 |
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
