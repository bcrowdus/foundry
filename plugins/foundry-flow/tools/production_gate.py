#!/usr/bin/env python3
"""The `production-gate` guardrail: refuse a production step until every merged run is authorized.

Usage, from the project root or with it named:

  python3 production_gate.py <project root>               is a release authorized now?
  python3 production_gate.py <project root> <command>...  would this command be refused?

The project names what reaches production in its `FLOW-RULES.md`, under `## Production steps`, one
pattern in backticks per line. The framework ships with none, so the gate refuses nothing until the
project names a step. A pattern is matched against each command in a shell line, after any
`NAME=value` settings before it: the command matches when it is the pattern, or the pattern followed
by a space and more arguments; `*` matches any characters, spaces included. A pattern
that starts `tool:` is matched against the name of a tool the agent calls, such as a deploy tool
an MCP server provides.

A release is authorized when at least one run has the technical lead's merge row in its `RUN.md`
*Approvals* table, and every run with a merge row also has the release manager's production row
(RULES.md rule 5). Both rows are written on the feature branch before the merge, so what is merged
carries its own authorization, and nothing merged without one can go out (Brinn, 2026-12-02).
Approvals are read by `flow_run.read_approvals`, as `run_status.py` and `stage-gate` read them.

Claude Code runs it before a shell command or an MCP tool call, through `hooks/flow_hook.py`, in a
project whose `## Feature Flow` block names it on its `- **Hooks:**` line. The project's own deploy
job runs `guardrails.py production` as its first step; that form checks the record whatever the
`- **Hooks:**` line says, since putting it in the deploy job is the project's choice. There is no
git hook: a deploy is not a commit.

It guards against a mistaken step, not a determined one: a command wrapped in another shell, or a
script that deploys from inside, is not seen here. The deploy job's own check is the one that
always runs. It reads the record, not the branch: a step run from a branch not yet merged passes
when every merged run is authorized.

The first form prints why a release is not authorized and exits 1, or exits 0 when it is. The second
prints the refusal and exits 1 when the command is a production step and no release is authorized,
and exits 0 otherwise, and also when the project does not name this hook. Both exit 0 when the
project has no `## Feature Flow` block. Standard library only.
"""
from __future__ import annotations

import fnmatch
import re
import sys
from pathlib import Path

from flow_run import Project, read_approvals, read_project, read_run, relative, rules_patterns

NAME = "production-gate"
HEADING = "Production steps"
TOOL_PREFIX = "tool:"
SEPARATORS_RE = re.compile(r"&&|\|\||[;|&\n]")
SETTING_RE = re.compile(r"^(?:[A-Za-z_][A-Za-z0-9_]*=\S*\s+)+")


def commands(line: str) -> list[str]:
    """Each command in a shell line, split at `;`, `&&`, `||`, `|`, `&` and new lines, without any
    `NAME=value` settings before it."""
    return [SETTING_RE.sub("", part.strip()) for part in SEPARATORS_RE.split(line) if part.strip()]


def production_step(project: Project, command: str | None = None,
                    tool: str | None = None) -> str | None:
    """The pattern that names this command or tool a production step, or None when none does."""
    for pattern in rules_patterns(project, HEADING):
        pattern = pattern.strip()
        if pattern.startswith(TOOL_PREFIX):
            if tool and fnmatch.fnmatchcase(tool, pattern[len(TOOL_PREFIX):].strip()):
                return pattern
        elif command and any(fnmatch.fnmatchcase(part, pattern)
                             or fnmatch.fnmatchcase(part, pattern + " *")
                             for part in commands(command)):
            return pattern
    return None


def unauthorized(project: Project) -> list[str]:
    """Why a release is not authorized now: one line per merged run missing its production row,
    or one line when no run has a merge row. Empty when the release is authorized."""
    runs = project.workspace / "runs"
    folders = sorted(path for path in runs.iterdir() if path.is_dir()) if runs.is_dir() else []
    merged: list[str] = []
    missing: list[str] = []
    for run in folders:
        text = read_run(run)
        if text is None:
            continue
        approvals, _ = read_approvals(text)
        if "merge" not in approvals:
            continue
        merged.append(run.name)
        if "production" not in approvals:
            where = relative(project, run / "RUN.md") or f"{run.name}/RUN.md"
            missing.append(f"run `{run.name}` has the technical lead's merge row but no release "
                           f"manager's production row in {where}")
    if not merged:
        return ["no run has the technical lead's merge row in its RUN.md, so nothing is authorized "
                "to go out"]
    return missing


def refusal(project: Project, command: str | None = None, tool: str | None = None) -> str | None:
    """Why this command or tool call is refused, or None when it may go ahead."""
    if NAME not in project.hooks:
        return None
    pattern = production_step(project, command, tool)
    if pattern is None:
        return None
    reasons = unauthorized(project)
    if not reasons:
        return None
    rules = relative(project, project.rules) if project.rules else "FLOW-RULES.md"
    step = f"`{tool}`" if tool and pattern.startswith(TOOL_PREFIX) else "this command"
    return (f"{NAME}: {step} reaches production (`{pattern}` in {rules}, ## {HEADING}), and no "
            f"release is authorized (RULES.md rule 5): " + "; ".join(reasons) + ". Ask the release "
            "manager to approve production and write the row in that RUN.md's Approvals table "
            "before this step. A development or test environment needs no approval.")


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: production_gate.py <project root> [<command>...]", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]))
    if project is None:
        return 0
    if len(argv) == 2:
        reasons = unauthorized(project)
        for reason in reasons:
            print(f"{NAME}: {reason}.")
        return 1 if reasons else 0
    reason = refusal(project, command=" ".join(argv[2:]))
    if reason:
        print(reason)
    return 1 if reason else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
