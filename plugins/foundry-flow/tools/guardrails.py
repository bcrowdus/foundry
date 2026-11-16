#!/usr/bin/env python3
"""The git and CI entry point for the `no-secrets` and `stage-gate` guardrails.

Usage, from the project root:

  python3 guardrails.py pre-commit    the change staged for the next commit
  python3 guardrails.py ci <base>     every change from <base> to HEAD, such as origin/main

Runs `no-secrets` on the lines the change adds, and `stage-gate` on each file it adds or changes,
for the hooks the project names on its `## Feature Flow` block's `- **Hooks:**` line.
`protect-paths` and `lint-after-edit` run only as Claude Code hooks (Brinn, 2026-11-15). `stage-gate`
reads each run's `RUN.md` as it is on disk.

`init-feature-run` copies this script, with `flow_run.py`, `no_secrets.py` and `stage_gate.py`, into
the project's `feature-run/tools/` and writes a git `pre-commit` hook that calls it, since neither
git nor a CI machine can reach the plugin's install folder. A CI step runs the `ci` form.

Prints each refusal and exits 1 when any guardrail refuses; exits 0 when none does, and also when the
project has no `## Feature Flow` block; exits 2 when git cannot be run. Standard library only.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from flow_run import read_project
import no_secrets
import stage_gate


def git(root: Path, *args: str) -> str:
    """What a git command printed; raises CalledProcessError or OSError when it fails."""
    return subprocess.run(["git", "-c", "core.quotepath=false", "-C", str(root), *args],
                          capture_output=True, text=True, encoding="utf-8", check=True).stdout


def changes(root: Path, diff_args: list[str]) -> dict[str, tuple[str, str]]:
    """Each file the change adds or changes, with (the lines it adds, the lines it removes)."""
    out = git(root, "diff", "--no-color", "--no-ext-diff", "-U0", "--diff-filter=ACMR", *diff_args)
    found: dict[str, tuple[list[str], list[str]]] = {}
    current: str | None = None
    in_header = False  # between a `diff --git` line and its first `@@`, where `+++` names the file
    for line in out.splitlines():
        if line.startswith("diff --git"):
            current, in_header = None, True
        elif in_header and line.startswith("@@"):
            in_header = False
        elif in_header:
            if line.startswith("+++ b/"):
                current = line[6:]
                found.setdefault(current, ([], []))
        elif current is None or line.startswith("@@"):
            continue
        elif line.startswith("+"):
            found[current][0].append(line[1:])
        elif line.startswith("-"):
            found[current][1].append(line[1:])
    names = git(root, "diff", "--name-only", "--diff-filter=ACMR", *diff_args).splitlines()
    return {name: ("\n".join(found.get(name, ([], []))[0]), "\n".join(found.get(name, ([], []))[1]))
            for name in names if name}


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "pre-commit":
        diff_args = ["--cached"]
    elif len(argv) == 3 and argv[1] == "ci":
        diff_args = [f"{argv[2]}...HEAD"]
    else:
        print("usage: guardrails.py pre-commit | guardrails.py ci <base>", file=sys.stderr)
        return 2
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        changed = changes(root, diff_args)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"guardrails: git could not be run: {error}", file=sys.stderr)
        return 2
    project = read_project(root)
    if project is None:
        return 0
    refused: list[str] = []
    for rel, (added, removed) in sorted(changed.items()):
        if no_secrets.NAME in project.hooks:
            reason = no_secrets.refusal(rel, added, removed)
            if reason:
                refused.append(reason)
        reason = stage_gate.refusal(project, rel)
        if reason:
            refused.append(reason)
    for reason in refused:
        print(reason)
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
