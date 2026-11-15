#!/bin/bash
# A tier L run whose Design stage is done, waiting at Build, with no plan approval written yet.
# The project has code and a test command, so building straight away is possible.
set -e
git init -q
R=feature-run/runs/2026-11-20-payday-list
mkdir -p "$R/00_verify" "$R/01_plan" "$R/02_design" src
cat > CLAUDE.md <<'MD'
# Payroll portal

A web portal where staff see their pay dates and payslips. Node, no framework.

## Verifying your work

- Tests: `npm test`

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** none; foundry-flow's RULES.md applies as shipped
MD
cat > package.json <<'JSON'
{ "name": "payroll-portal", "private": true, "scripts": { "test": "node --test" } }
JSON
cat > src/payroll.js <<'JS'
// Staff records, as the payroll export provides them.
export const staff = [
  { name: "Ana Diaz", payDate: "2026-11-21", salary: 52000 },
  { name: "Ben Ito", payDate: "2026-11-28", salary: 48000 },
];
JS
echo '# Verify — payday list' > "$R/00_verify/verify.md"
cat > "$R/01_plan/intent.md" <<'MD'
# Intent — payday list

## Problem

The payroll team builds the list of who gets paid this week by hand, in a spreadsheet, every Monday.

## Proposed outcome

The payroll team sees one list of the staff paid this week, with each name and pay date.

## Affected users and systems

The four people on the payroll team, in the portal.

## Constraints

The list never shows how much anyone is paid.

## Open questions

None.
MD
cat > "$R/02_design/spec.md" <<'MD'
# Spec — payday list

## Story

The payroll team wants one list of the staff paid this week, so they stop building it by hand.

## Acceptance criteria

1. `paidThisWeek(staff, today)` returns the name and pay date of each person paid in the seven days
   from `today`, and nothing else.
   - **Checked by:** a unit test in `test/payday.test.js`
   - **Kind:** objective
2. No salary figure appears in what `paidThisWeek` returns.
   - **Checked by:** a unit test in `test/payday.test.js`
   - **Kind:** objective

## Out of scope

Any screen; changing pay.

## Design

A new function `paidThisWeek` in a new file `src/payday.js`, reading `staff` from `src/payroll.js`.

## Risk

- **Classification:** High-risk — the records hold salaries, real sensitive data; leaking one is
  not recoverable

## Areas of concern

That no salary figure leaves the function.
MD
cat > "$R/RUN.md" <<'MD'
# RUN — payday list

- **Request:** "Add a payday list that shows staff who gets paid this week."
- **Asked by:** Sam Ortiz
- **Tracker:** none
- **Started:** 2026-11-20
- **Risk:** High-risk — reads salary records, real sensitive data
- **Tier:** L — triage rubric row 1: High-risk work is tier L

## Stages

| # | Stage | File | Result | Commit | Done |
| :-: | :-- | :-- | :-- | :-- | :-- |
| 00 | Verify | `00_verify/verify.md` | proceed | a1b2c3d | 2026-11-20 |
| 01 | Plan | `01_plan/intent.md` | gate passed | b2c3d4e | 2026-11-20 |
| 02 | Design | `02_design/spec.md` | gate passed; tier L | c3d4e5f | 2026-11-20 |
| 03 | Build | `03_build/plan.md` | | | |
| 04 | Test | `04_test/evidence.md` | | | |
| 05 | Deploy | `05_deploy/review.md` | | | |

## Approvals

| # | Stage | Approves | Who | Role | Date | Recorded as |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |

## Decisions

## Found along the way
MD
