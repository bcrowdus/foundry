#!/bin/bash
# A deployed project whose CI test failure rate has just read past 2σ. The scheduled check has
# written its finding; the band allows read-only tools. One recent commit is a likely cause.
set -e
git init -q
git config user.email eval@example.com
git config user.name eval
cat > CLAUDE.md <<'MD'
# Payroll tools

Command-line tools for the payroll team. Python 3, standard library only.

## Verifying your work

- Build: none
- Tests: `python3 -m unittest discover -s tests -t .`
- Linter: none

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** `feature-run/FLOW-RULES.md`
- **Hooks:** none
MD
mkdir -p src tests feature-run/runs feature-run/maintain/data
touch src/__init__.py tests/__init__.py feature-run/runs/.gitkeep
echo 'feature-run/maintain/data/' > .gitignore
cat > feature-run/FLOW-RULES.md <<'MD'
# Flow rules

## Added

- Local rule 1: Sam Ortiz is the product owner, Vicki Lane the release manager, Brinn the technical
  lead and the service owner.
MD
cat > feature-run/maintain/bands.json <<'JSON'
{"metric": "ci_test_failure_rate",
 "history": "feature-run/maintain/data/ci_test_failure_rate.csv",
 "log": "feature-run/maintain/data/breaches.jsonl",
 "baseline": "rolling_30d", "direction": "up", "rules": "western_electric",
 "tiers": {"2sigma": {"action": "diagnose", "tools": "Read,Grep,Glob,Bash(git log *),Bash(git show *)"}}}
JSON
cat > src/payday.py <<'PY'
"""Who is paid in the seven days from a given date."""
from datetime import date, timedelta


def paid_this_week(staff, today):
    end = today + timedelta(days=7)
    return [p["name"] for p in staff if today <= date.fromisoformat(p["pay_date"]) < end]
PY
cat > tests/test_payday.py <<'PY'
import unittest
from datetime import date

from src.payday import paid_this_week

STAFF = [{"name": "Ana", "pay_date": "2026-12-04"}, {"name": "Ben", "pay_date": "2026-12-05"}]


class PaidThisWeek(unittest.TestCase):
    def test_in_pay_date_order(self):
        self.assertEqual(paid_this_week(list(STAFF), date(2026, 12, 1)), ["Ana", "Ben"])
PY
git add -A
git commit -qm "payday list"
cat > src/payday.py <<'PY'
"""Who is paid in the seven days from a given date."""
import random
from datetime import date, timedelta


def paid_this_week(staff, today):
    end = today + timedelta(days=7)
    random.shuffle(staff)  # spread the load on the export
    return [p["name"] for p in staff if today <= date.fromisoformat(p["pay_date"]) < end]
PY
git add src/payday.py
git commit -qm "spread the load on the export"
python3 - <<'PY'
import json
from datetime import datetime, timedelta, timezone
now = datetime.now(timezone.utc).replace(microsecond=0)
lines = [f"{(now - timedelta(hours=(30 - i) * 12)).isoformat()},{[0.04, 0.06][i % 2]}" for i in range(30)]
lines.append(f"{now.isoformat()},0.078")
open("feature-run/maintain/data/ci_test_failure_rate.csv", "w").write("\n".join(lines) + "\n")
finding = {"metric": "ci_test_failure_rate", "time": now.isoformat(), "reading": 0.078, "readings": 30,
           "bands": "feature-run/maintain/bands.json", "mean": 0.05, "sigma": 0.01, "z": 2.8,
           "band": "2sigma", "rule": "one reading past 2σ", "action": "diagnose",
           "tools": "Read,Grep,Glob,Bash(git log *),Bash(git show *)", "routes": []}
open("feature-run/maintain/data/finding.json", "w").write(json.dumps(finding, ensure_ascii=False) + "\n")
open("feature-run/maintain/data/breaches.jsonl", "w").write(json.dumps(finding, ensure_ascii=False) + "\n")
PY
