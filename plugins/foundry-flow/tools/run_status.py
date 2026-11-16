#!/usr/bin/env python3
"""Report where each feature run stands: each stage's file, and each approval its tier keeps.

Usage: python3 run_status.py [<feature-run folder>]   (default: ./feature-run)

Reads every runs/<date>-<name>/RUN.md under the folder. A stage file that exists is never reported as
approved: an approval is a row in the run's *Approvals* table and nothing else (RULES.md rule 2).
The rows are read by `flow_run.read_approvals`, the same function the `stage-gate` hook uses.

Exits 0 when every run could be read, 1 when any approval row is malformed, and 2 when the folder
has no runs/ to read. Standard library only, so it runs wherever Python 3 does.
"""
from __future__ import annotations

import sys
from pathlib import Path

from flow_run import APPROVALS, STAGES, TIER_KEEPS, read_approvals, read_run, tier_of


def report_run(run: Path) -> bool:
    """Print one run's state. Returns False when its approvals table has a malformed row."""
    text = read_run(run)
    if text is None:
        print(f"{run.name}: no RUN.md — not a run folder")
        return True
    tier = tier_of(text)
    approvals, problems = read_approvals(text)
    keeps = TIER_KEEPS.get(tier, ())
    print(f"{run.name}  (tier {tier or 'not set'})")
    for stage, filename in STAGES:
        present = (run / stage / filename).is_file()
        line = f"  {stage:<10} {filename:<12} {'present' if present else 'missing'}"
        notes = []
        for approves, (owner_stage, _) in APPROVALS.items():
            if owner_stage != stage:
                continue
            every_tier = all(approves in kept for kept in TIER_KEEPS.values())
            if approves in approvals:
                notes.append(f"{approves} approved by {approvals[approves]}")
            elif tier is None and not every_tier:
                notes.append(f"{approves}: tier not set, so not known whether it is needed")
            elif every_tier or approves in keeps:
                notes.append(f"{approves}: NOT APPROVED, no approval row")
        print(line + ("  — " + "; ".join(notes) if notes else ""))
    for problem in problems:
        print(f"  MALFORMED approval row — {problem}")
    return not problems


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else Path("feature-run")
    runs_dir = root / "runs"
    if not runs_dir.is_dir():
        print(f"{runs_dir}: no runs folder to read", file=sys.stderr)
        return 2
    runs = sorted(path for path in runs_dir.iterdir() if path.is_dir())
    if not runs:
        print(f"{runs_dir}: no runs yet")
        return 0
    ok = True
    for run in runs:
        ok = report_run(run) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
