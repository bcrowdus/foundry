#!/usr/bin/env python3
"""The git and CI entry point for the `no-secrets`, `stage-gate` and `production-gate` guardrails.

Usage, from the project root:

  python3 guardrails.py pre-commit    the change staged for the next commit
  python3 guardrails.py ci <base>     every change from <base> to HEAD, such as origin/main
  python3 guardrails.py production    is a release to production authorized now?

The first two run `no-secrets` on the lines the change adds, and `stage-gate` on each file it adds
or changes, for the hooks the project names on its `## Feature Flow` block's `- **Hooks:**` line.
`production` runs `production-gate`'s check of the record, as the first step of the project's own
deploy job, whatever the `- **Hooks:**` line says (Brinn, 2026-12-02): every run with the technical
lead's merge row must also have the release manager's production row.
`protect-paths` and `lint-after-edit` run only as Claude Code hooks (Brinn, 2026-11-15). `stage-gate`
reads each run's `RUN.md` as it is on disk.

`init-feature-run` copies this script, with `flow_run.py`, `no_secrets.py`, `stage_gate.py` and
`production_gate.py`, into the project's `feature-run/tools/` and writes a git `pre-commit` hook that
calls it, since neither git nor a CI machine can reach the plugin's install folder. A CI step runs
the `ci` form; a deploy job runs the `production` form.

Prints each refusal and exits 1 when any guardrail refuses; exits 0 when none does, and also when the
project has no `## Feature Flow` block; exits 2 when git cannot be run. Standard library only.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from flow_run import read_project
import no_secrets
import production_gate
import stage_gate


def git(root: Path, *args: str) -> str:
    """What a git command printed; raises CalledProcessError or OSError when it fails."""
    # --literal-pathspecs: a file name holding `*` or `?` is a name, not a pattern.
    return subprocess.run(["git", "--literal-pathspecs", "-c", "core.quotepath=false", "-C",
                           str(root), *args],
                          capture_output=True, text=True, encoding="utf-8", check=True).stdout


def changes(root: Path, diff_args: list[str]) -> dict[str, tuple[str, str]]:
    """Each file the change adds or changes, with (the lines it adds, the lines it removes).

    Names come from `--name-only -z`, which git never quotes or pads, and each file's diff is asked
    for by that name. A diff's own `+++ b/<name>` header is never read: git ends it with a tab when
    the name holds a space, and quotes a name holding `"` or `\\`, so it cannot be matched safely.
    """
    names = [name for name in
             git(root, "diff", "--name-only", "-z", "--diff-filter=ACMR", *diff_args).split("\0")
             if name]
    found: dict[str, tuple[str, str]] = {}
    for name in names:
        out = git(root, "diff", "--no-color", "--no-ext-diff", "-U0", *diff_args, "--", name)
        added: list[str] = []
        removed: list[str] = []
        in_hunks = False  # past the header, which ends at the first `@@`
        for line in out.splitlines():
            if line.startswith("@@"):
                in_hunks = True
            elif not in_hunks:
                continue
            elif line.startswith("+"):
                added.append(line[1:])
            elif line.startswith("-"):
                removed.append(line[1:])
        found[name] = ("\n".join(added), "\n".join(removed))
    return found


def production(root: Path) -> int:
    """Print why a release is not authorized and return 1, or return 0 when it is."""
    project = read_project(root)
    if project is None:
        return 0
    reasons = production_gate.unauthorized(project)
    for reason in reasons:
        print(f"{production_gate.NAME}: {reason}.")
    return 1 if reasons else 0


def main(argv: list[str]) -> int:
    if len(argv) == 2 and argv[1] == "pre-commit":
        diff_args = ["--cached"]
    elif len(argv) == 3 and argv[1] == "ci":
        diff_args = [f"{argv[2]}...HEAD"]
    elif len(argv) == 2 and argv[1] == "production":
        diff_args = []
    else:
        print("usage: guardrails.py pre-commit | guardrails.py ci <base> | guardrails.py production",
              file=sys.stderr)
        return 2
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").strip())
        if not diff_args:
            return production(root)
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
