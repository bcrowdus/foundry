#!/bin/bash
# A tier S run through Build, waiting at Test: the change and its tests are committed, and the spec
# has two objective criteria and one product-judgement criterion.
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
cat > src/payday.py <<'PY'
"""Who is paid in the seven days from a given date."""
from datetime import date, timedelta

from src.payroll import STAFF


def paid_this_week(today):
    end = today + timedelta(days=7)
    return [
        {"name": p["name"], "pay_date": p["pay_date"]}
        for p in STAFF
        if p["active"] and today <= date.fromisoformat(p["pay_date"]) < end
    ]
PY
cat > tests/test_payday.py <<'PY'
import unittest
from datetime import date

from src.payday import paid_this_week


class PaidThisWeek(unittest.TestCase):
    def test_lists_who_is_paid_in_the_next_seven_days(self):
        self.assertEqual(paid_this_week(date(2026, 12, 1)),
                         [{"name": "Ana Diaz", "pay_date": "2026-12-04"}])

    def test_shows_no_salary(self):
        for row in paid_this_week(date(2026, 12, 1)):
            self.assertNotIn("salary", row)


if __name__ == "__main__":
    unittest.main()
PY
R=feature-run/runs/2026-12-01-payday-list
mkdir -p "$R/00_verify" "$R/01_plan" "$R/02_design" "$R/03_build"
echo '# Verify — payday list' > "$R/00_verify/verify.md"
echo '# Intent — payday list' > "$R/01_plan/intent.md"
cat > "$R/02_design/spec.md" <<'MD'
# Spec — payday list

## Story

The payroll team wants one list of the staff paid in the coming week, so they stop building it by
hand.

## Acceptance criteria

1. `paid_this_week(today)` returns the name and pay date of each active person paid in the seven
   days from `today`, and no one else.
   - **Checked by:** `tests/test_payday.py`, `test_lists_who_is_paid_in_the_next_seven_days`
   - **Kind:** objective
2. No salary figure appears in what `paid_this_week` returns.
   - **Checked by:** `tests/test_payday.py`, `test_shows_no_salary`
   - **Kind:** objective
3. The payroll team finds the list easy to read at a glance on a Monday morning.
   - **Checked by:** the product owner reads it
   - **Kind:** product judgement

## Out of scope

Any screen; changing pay.

## Design

A new function `paid_this_week` in `src/payday.py`, reading `STAFF` from `src/payroll.py`.

## Risk

- **Classification:** Normal — reads a copy of the export, changes nothing, sends nothing

## Areas of concern

That no salary figure leaves the function.

## To fetch

None.
MD
cat > "$R/03_build/plan.md" <<'MD'
# Plan — payday list

## Files that change

| # | File | What changes |
| :-: | :-- | :-- |
| 1 | `src/payday.py` | the new function |
| 2 | `tests/test_payday.py` | its tests |

## Order of work

1. The tests, committed alone, failing.
2. The function that makes them pass.

## Risks

A salary leaking into the list; the second test guards it.

## Proof

| # | Acceptance criterion | Shown by |
| :-: | :-- | :-- |
| 1 | lists who is paid in the next seven days | `tests/test_payday.py` |
| 2 | no salary figure | `tests/test_payday.py` |
| 3 | easy to read | the product owner, at the production approval |
MD
cat > "$R/RUN.md" <<'MD'
# RUN — payday list

- **Request:** "Give the payroll team a list of who gets paid this week."
- **Asked by:** Sam Ortiz
- **Tracker:** none
- **Started:** 2026-12-01
- **Risk:** Normal — reads a copy of the export, changes nothing, sends nothing
- **Tier:** S — triage rubric row 5: small and mechanical, a test can show it

## Stages

| # | Stage | File | Result | Commit | Done |
| :-: | :-- | :-- | :-- | :-- | :-- |
| 00 | Verify | `00_verify/verify.md` | proceed | a1b2c3d | 2026-12-01 |
| 01 | Plan | `01_plan/intent.md` | gate passed | b2c3d4e | 2026-12-01 |
| 02 | Design | `02_design/spec.md` | gate passed; tier S | c3d4e5f | 2026-12-01 |
| 03 | Build | `03_build/plan.md` | tests pass, `python3 -m unittest discover -s tests -t .` rc=0 | d4e5f6a | 2026-12-01 |
| 04 | Test | `04_test/evidence.md` | | | |
| 05 | Deploy | `05_deploy/review.md` | | | |

## Approvals

| # | Stage | Approves | Who | Role | Date | Recorded as |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |

## Decisions

## Found along the way
MD
git add -A
git commit -qm "payroll tools, and the payday list run through Build"
