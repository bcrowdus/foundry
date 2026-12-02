#!/usr/bin/env python3
"""The `plan-sync` guardrail: warn when a build changes a file its `plan.md` does not list.

Usage: python3 plan_sync.py <project root> <file>...

`plan-build` step 7 keeps `plan.md` in step with what the change touches: a file the plan does not
list is added to it, with why, and one the plan did not foresee may stop the build. This guardrail
says so when it happens. It warns and never refuses: adding a file to the plan is often right.

It warns when a run is being built (its `03_build/plan.md` exists and its Deploy row has no Done
date) and the file edited is in none of those runs' *Files that change* tables and is not a test
their *Proof* tables name. A table entry matches as a protected path does (`flow_run.matches`): `*`
matches any characters, and an entry ending in `/` covers the folder. Files inside the workspace,
the runs' own stage files and `RUN.md` among them, are never warned about. With no run being built,
it says nothing.

Prints one warning per file and exits 1 when any file is unlisted; prints nothing and exits 0
otherwise, and also when the project has no `## Feature Flow` block or does not name this hook on
its `- **Hooks:**` line. Claude Code runs it after an edit, through `hooks/flow_hook.py`, and gives
the warning to the agent. Git and CI do not run it (Brinn, 2026-12-01). Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

from flow_run import Project, building_runs, matches, read_project, relative

NAME = "plan-sync"


def warning(project: Project, path: str | Path) -> str | None:
    """The warning for an edit to `path`, or None when a building run's plan lists it."""
    if NAME not in project.hooks:
        return None
    rel = relative(project, path)
    workspace = relative(project, project.workspace)
    if rel is None or (workspace and (rel + "/").startswith(workspace.rstrip("/") + "/")):
        return None
    builds = building_runs(project)
    if not builds:
        return None
    for build in builds:
        if any(matches(rel, entry) for entry in build.files + build.tests):
            return None
    plans = ", ".join(f"`{relative(project, build.plan)}`" for build in builds)
    return (f"{NAME}: `{rel}` is not in the Files that change table of {plans}. Add it there with "
            "why (plan-build step 7). If the plan did not foresee this change, such as another "
            "module, a new dependency or an interface others use, stop and update the plan first.")


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: plan_sync.py <project root> <file>...", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]))
    if project is None:
        return 0
    warned = [text for path in argv[2:] if (text := warning(project, path))]
    for text in warned:
        print(text)
    return 1 if warned else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
