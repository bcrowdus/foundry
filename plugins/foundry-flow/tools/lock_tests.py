#!/usr/bin/env python3
"""The `lock-tests` guardrail: ask before an edit to a run's committed test.

Usage: python3 lock_tests.py <project root> <file>...

Build commits the test alone, failing, and then the change that makes it pass (`plan-build`
step 6). A build that can edit its own test can make any change pass, so once the test is
committed, an edit to it asks first (playbook p.32). It asks rather than refuses, as dts7x-tooling's
`issue_test_guard_hook.py` does: a test can need to change for a good reason, and a person decides.

It asks when all of these hold:

- the file is named in backticks in the *Proof* table of a run's `03_build/plan.md`;
- that run's Deploy row has no Done date, so the change is still being made or fixed;
- git has a commit touching the file made after the commit that added the plan, so this run has
  committed its test.

A test file committed before the run is not locked until the run commits to it: the build adds its
failing test to an existing test file without being asked (Brinn, 2026-12-02, stage 06 review). It
locks in every run, bug or feature (Brinn, 2026-12-01). A write made through the shell is not
seen here; the Test stage reads each test's history and reports one changed after its first commit.

Prints one question per locked file and exits 1 when any file is locked; prints nothing and exits 0
otherwise, and also when the project has no `## Feature Flow` block or does not name this hook on
its `- **Hooks:**` line. Claude Code runs it before an edit, through `hooks/flow_hook.py`, and asks
the person. Git and CI do not run it (Brinn, 2026-12-01): a git hook cannot ask. Standard library
only.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from flow_run import Project, building_runs, read_project, relative

NAME = "lock-tests"


def _git_log(project: Project, *args: str) -> str:
    """The output of `git log` with `args`, or "" when git cannot run or fails."""
    try:
        return subprocess.run(["git", "--literal-pathspecs", "-C", str(project.root), "log", *args],
                              capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def committed(project: Project, rel: str, plan: str) -> bool:
    """True when a commit touching `rel` came after the commit that added `plan`."""
    added = _git_log(project, "--diff-filter=A", "--format=%H", "-1", "--", plan)
    if not added:
        return False
    return bool(_git_log(project, "-1", "--format=%h", f"{added}..HEAD", "--", rel))


def question(project: Project, path: str | Path) -> str | None:
    """What to ask before an edit to `path`, or None when it may go ahead without asking."""
    if NAME not in project.hooks:
        return None
    rel = relative(project, path)
    if rel is None:
        return None
    for build in building_runs(project):
        plan = relative(project, build.plan)
        if rel in build.tests and plan and committed(project, rel, plan):
            return (f"{NAME}: `{rel}` is the committed test for run `{build.name}` ({plan}, Proof). "
                    "A build does not change its own test to make the change pass: a test that "
                    "must change goes back to the plan, and is said in RUN.md. Edit it anyway?")
    return None


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: lock_tests.py <project root> <file>...", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]))
    if project is None:
        return 0
    asked = [text for path in argv[2:] if (text := question(project, path))]
    for text in asked:
        print(text)
    return 1 if asked else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
