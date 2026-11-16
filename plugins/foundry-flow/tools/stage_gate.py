#!/usr/bin/env python3
"""The `stage-gate` guardrail: refuse a write into a run's stage folder before the stage may start.

Usage: python3 stage_gate.py <project root> <file>...

A file under `<workspace>/runs/<run>/<NN_stage>/` may be written only when the stage before it is
recorded as done in the run's `RUN.md` (RULES.md rule 2):

- the previous stage's file exists;
- the previous stage's row in the *Stages* table has a `YYYY-MM-DD` date under Done;
- the approval that belongs to the previous stage is in the *Approvals* table, where the run's tier
  keeps it. Today only one approval belongs to a stage another stage follows: the plan, at
  `03_build`, kept by tiers M and L and by all High-risk work. While the tier is not set, a write
  past `03_build` is refused, since it is not known whether the plan approval is needed.

`00_verify`, `RUN.md` itself and any file outside a stage folder are never refused. Approvals are
read by `flow_run.read_approvals`, the function `run_status.py` uses, so the two never disagree.
Whether the stage file is committed is not checked; the Done date is the record of that.

Prints one refusal per file refused and exits 1 when any is; prints nothing and exits 0 otherwise,
and also when the project has no `## Feature Flow` block or does not name this hook on its
`- **Hooks:**` line. Claude Code runs it before an edit, through `hooks/flow_hook.py`; git and CI
run it on the files a change touches, through `guardrails.py`. Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

from flow_run import (APPROVALS, STAGES, TIER_KEEPS, Project, read_approvals, read_project,
                      read_run, relative, stage_done, tier_of)

NAME = "stage-gate"
STAGE_INDEX = {stage: index for index, (stage, _) in enumerate(STAGES)}


def refusal(project: Project, path: str | Path) -> str | None:
    """Why a write to `path` is refused, or None when it may go ahead."""
    if NAME not in project.hooks:
        return None
    rel = relative(project, path)
    runs = relative(project, project.workspace / "runs")
    if rel is None or runs is None or not rel.startswith(runs + "/"):
        return None
    parts = rel[len(runs) + 1:].split("/")
    if len(parts) < 3 or parts[1] not in STAGE_INDEX:
        return None
    run_name, stage = parts[0], parts[1]
    index = STAGE_INDEX[stage]
    if index == 0:
        return None
    previous, previous_file = STAGES[index - 1]
    run = project.workspace / "runs" / run_name
    text = read_run(run)
    where = f"{runs}/{run_name}/RUN.md"
    if text is None:
        return f"{NAME}: `{rel}` is in run `{run_name}`, which has no RUN.md. Start the run first."
    missing: list[str] = []
    if not (run / previous / previous_file).is_file():
        missing.append(f"`{previous}/{previous_file}` does not exist")
    if not stage_done(text, previous):
        missing.append(f"the {previous} row in {where} has no Done date")
    approvals, _ = read_approvals(text)
    tier = tier_of(text)
    for approves, (owner_stage, role) in APPROVALS.items():
        if owner_stage != previous or approves in approvals:
            continue
        if tier is None and not all(approves in kept for kept in TIER_KEEPS.values()):
            missing.append(f"the tier is not set, so it is not known whether the {approves} "
                           f"approval is needed")
        elif approves in TIER_KEEPS.get(tier, TIER_KEEPS["L"]):
            missing.append(f"tier {tier} keeps the {role}'s {approves} approval, and {where} "
                           f"has no {approves} row in its Approvals table")
    if not missing:
        return None
    return (f"{NAME}: `{rel}` belongs to {stage}, which cannot start yet (RULES.md rule 2): "
            + "; ".join(missing) + ". Finish that stage, or ask for the approval and write its "
            "row in RUN.md, before writing here.")


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: stage_gate.py <project root> <file>...", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]))
    if project is None:
        return 0
    refused = [reason for path in argv[2:] if (reason := refusal(project, path))]
    for reason in refused:
        print(reason)
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
