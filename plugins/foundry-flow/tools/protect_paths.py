#!/usr/bin/env python3
"""The `protect-paths` guardrail: refuse an edit to a path the project lists as protected.

Usage: python3 protect_paths.py <project root> <file>...

The project lists its protected paths in its `FLOW-RULES.md`, under `## Protected paths`, one
pattern in backticks per line (`flow_run.matches` says how a pattern matches). Prints one refusal
per protected file and exits 1 when any file is protected; prints nothing and exits 0 otherwise,
and also when the project has no `## Feature Flow` block or does not name this hook on its
`- **Hooks:**` line. Claude Code runs it through `hooks/flow_hook.py` before an edit. Git and CI do
not run it (Brinn, 2026-11-15): a person may change a protected file on purpose.

Standard library only.
"""
from __future__ import annotations

import sys
from pathlib import Path

from flow_run import Project, matches, protected_patterns, read_project, relative

NAME = "protect-paths"


def refusal(project: Project, path: str | Path) -> str | None:
    """Why an edit to `path` is refused, or None when it may go ahead."""
    if NAME not in project.hooks:
        return None
    rel = relative(project, path)
    if rel is None:
        return None
    for pattern in protected_patterns(project):
        if matches(rel, pattern):
            rules = relative(project, project.rules) if project.rules else "FLOW-RULES.md"
            return (
                f"{NAME}: `{rel}` is a protected path (`{pattern}` in {rules}, ## Protected paths). "
                "An agent does not edit it. If it must change, stop and ask the technical lead: "
                "a person edits it, or takes it off the list."
            )
    return None


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: protect_paths.py <project root> <file>...", file=sys.stderr)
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
