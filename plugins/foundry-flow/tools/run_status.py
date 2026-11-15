#!/usr/bin/env python3
"""Report where each feature run stands: each stage's file, and each approval its tier keeps.

Usage: python3 run_status.py [<feature-run folder>]   (default: ./feature-run)

Reads every runs/<date>-<name>/RUN.md under the folder. A stage file that exists is never reported as
approved: an approval is a row in the run's *Approvals* table and nothing else (RULES.md rule 2).

Exits 0 when every run could be read, 1 when any approval row is malformed, and 2 when the folder
has no runs/ to read. Standard library only, so it runs wherever Python 3 does.
"""
from __future__ import annotations

import re
import sys
from datetime import date
from pathlib import Path

STAGES: tuple[tuple[str, str], ...] = (
    ("00_verify", "verify.md"),
    ("01_plan", "intent.md"),
    ("02_design", "spec.md"),
    ("03_build", "plan.md"),
    ("04_test", "evidence.md"),
    ("05_deploy", "review.md"),
)

# Each approval the flow uses: what is approved, the stage it belongs to, and who gives it (rule 4).
APPROVALS: dict[str, tuple[str, str]] = {
    "plan": ("03_build", "technical lead"),
    "merge": ("05_deploy", "technical lead"),
    "production": ("05_deploy", "release manager"),
}

# The approvals each tier keeps (rule 4). High-risk work is tier L whatever its size.
TIER_KEEPS: dict[str, tuple[str, ...]] = {
    "S": ("merge", "production"),
    "M": ("plan", "merge", "production"),
    "L": ("plan", "merge", "production"),
}

RECORDED_AS = ("merge:", "review closed:", "message:")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
TIER_RE = re.compile(r"^- \*\*Tier:\*\*\s*(\S+)", re.M)
RISK_RE = re.compile(r"^- \*\*Risk:\*\*\s*(\S+)", re.M)


def section(text: str, heading: str) -> str:
    """The body of one `## ` section, or '' when the run has none."""
    parts = re.split(rf"^## {re.escape(heading)}\s*$", text, maxsplit=1, flags=re.M)
    return re.split(r"^## ", parts[1], maxsplit=1, flags=re.M)[0] if len(parts) == 2 else ""


def read_approvals(text: str) -> tuple[dict[str, str], list[str]]:
    """The approvals recorded, keyed by what they approve, and a problem line for each bad row."""
    found: dict[str, str] = {}
    problems: list[str] = []
    rows = [line for line in section(text, "Approvals").splitlines() if line.strip().startswith("|")]
    for line in rows[2:]:  # the first two are the header and its divider
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 7:
            problems.append(f"has {len(cells)} cells, not 7: {line.strip()}")
            continue
        _, stage, approves, who, role, when, recorded = cells
        expected = APPROVALS.get(approves)
        if expected is None:
            problems.append(f"approves '{approves}', not one of {', '.join(APPROVALS)}: {line.strip()}")
            continue
        if stage != expected[0]:
            problems.append(f"'{approves}' belongs to {expected[0]}, not '{stage}': {line.strip()}")
            continue
        if role != expected[1]:
            problems.append(f"'{approves}' is given by the {expected[1]}, not '{role}': {line.strip()}")
            continue
        if not who:
            problems.append(f"names nobody in Who: {line.strip()}")
            continue
        try:
            date.fromisoformat(when)
        except ValueError:
            problems.append(f"date '{when}' is not YYYY-MM-DD: {line.strip()}")
            continue
        if not recorded.startswith(RECORDED_AS) or not recorded.split(":", 1)[1].strip():
            problems.append(
                f"'Recorded as' must start with {', '.join(RECORDED_AS)} and say where: {line.strip()}"
            )
            continue
        found[approves] = f"{who}, {when}"
    return found, problems


def tier_of(text: str) -> str | None:
    """The run's tier, S, M or L, or None while Design has not set it. High-risk counts as L."""
    risk = RISK_RE.search(text)
    if risk and risk.group(1).lower().startswith("high"):
        return "L"
    tier = TIER_RE.search(text)
    value = tier.group(1).strip("*.,") if tier else ""
    return value if value in TIER_KEEPS else None


def report_run(run: Path) -> bool:
    """Print one run's state. Returns False when its approvals table has a malformed row."""
    run_md = run / "RUN.md"
    if not run_md.is_file():
        print(f"{run.name}: no RUN.md — not a run folder")
        return True
    text = COMMENT_RE.sub("", run_md.read_text(encoding="utf-8"))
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
