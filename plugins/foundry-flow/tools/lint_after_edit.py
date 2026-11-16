#!/usr/bin/env python3
"""The `lint-after-edit` guardrail: run the project's formatter and linter on a file just edited.

Usage: python3 lint_after_edit.py <project root> <file>

Runs the commands on the `- **Formatter:**` and `- **Linter:**` lines of the *Verifying your work*
section in the project's `CLAUDE.md`, formatter first. `{file}` in a command is replaced with the
edited file's path, in double quotes; a command without it runs as written. A line that is missing,
still holds the template's `[...]`, or says `none` is skipped. It never installs a formatter or a
linter: a command that is not found is reported as such.

Prints what a command printed when it exits with a failure, and exits 1; prints nothing and exits 0
when every command passed, and also when the project has no `## Feature Flow` block, does not name
this hook on its `- **Hooks:**` line, or the file is outside the project. Claude Code runs it after
an edit, through `hooks/flow_hook.py`, and gives what it printed to the agent. Git and CI do not
run it (Brinn, 2026-11-15): the project's own checks run its linter there. Standard library only.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from flow_run import Project, read_project, relative

NAME = "lint-after-edit"
TIMEOUT_SECONDS = 60
NOT_FOUND = (127, 9009)  # the exit code of a command that is not found: sh, then Windows cmd


def commands(project: Project, rel: str) -> list[tuple[str, str]]:
    """Each (label, command) to run on `rel`, formatter first."""
    found = [("formatter", project.formatter), ("linter", project.linter)]
    return [(label, command.replace("{file}", f'"{rel}"')) for label, command in found if command]


def report(project: Project, path: str | Path) -> str | None:
    """What failed when the formatter and linter ran on `path`, or None when nothing did."""
    if NAME not in project.hooks:
        return None
    rel = relative(project, path)
    if rel is None:
        return None
    failures: list[str] = []
    for label, command in commands(project, rel):
        try:
            done = subprocess.run(command, shell=True, cwd=project.root, capture_output=True,
                                  text=True, timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            failures.append(f"the {label}, `{command}`, did not finish in {TIMEOUT_SECONDS} seconds")
            continue
        if done.returncode == 0:
            continue
        printed = (done.stdout + done.stderr).strip()
        if done.returncode in NOT_FOUND:
            failures.append(f"the {label}, `{command}`, was not found; this hook never installs "
                            f"one, so install it or correct the command in CLAUDE.md:\n{printed}")
        else:
            failures.append(f"the {label}, `{command}`, exited {done.returncode}:\n{printed}")
    if not failures:
        return None
    return f"{NAME}: after the edit to `{rel}`, " + "\n\n".join(failures)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: lint_after_edit.py <project root> <file>", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]))
    if project is None:
        return 0
    found = report(project, argv[2])
    if found:
        print(found)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
