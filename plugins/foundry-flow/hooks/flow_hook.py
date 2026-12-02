#!/usr/bin/env python3
"""Claude Code's entry point for foundry-flow's seven guardrails, in `tools/`.

Usage, from `hooks.json`: python3 flow_hook.py <protect-paths | no-secrets | stage-gate |
lock-tests | lint-after-edit | plan-sync | production-gate>

Reads the hook input from stdin and finds the project from `CLAUDE_PROJECT_DIR` or the input's
`cwd`. Before an Edit, Write, MultiEdit or NotebookEdit, the first three refuse the edit with the
guardrail's reason, which the agent sees, and `lock-tests` asks the person first. After one,
`lint-after-edit` hands the agent what the formatter or linter printed when either failed, and
`plan-sync` warns it of a file the plan does not list. Before a Bash command or an MCP tool call,
`production-gate` refuses a step the project names as reaching production until the release is
authorized. Each does nothing in a project whose `CLAUDE.md` does not name it on the
`## Feature Flow` block's `- **Hooks:**` line.

A write made through Bash, such as a redirect, is not seen here; the git `pre-commit` hook and the
CI step catch a credential or an early stage file at the commit.

It prints nothing and exits 0 when it has nothing to say, and also when it cannot read its input or
anything goes wrong: a hook never blocks a session on bad input.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def edit_text(tool: str, tool_input: dict, target: Path) -> tuple[str, str]:
    """(the text the edit writes, the text it replaces), for `no-secrets`."""
    if tool == "Edit":
        return str(tool_input.get("new_string") or ""), str(tool_input.get("old_string") or "")
    if tool == "MultiEdit":
        edits = [edit for edit in tool_input.get("edits") or [] if isinstance(edit, dict)]
        return ("\n".join(str(edit.get("new_string") or "") for edit in edits),
                "\n".join(str(edit.get("old_string") or "") for edit in edits))
    new = str(tool_input.get("content") or tool_input.get("new_source") or "")
    try:
        old = target.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        old = ""
    return new, old


def decide(guardrail: str, event: dict) -> dict | None:
    """The hook output for one guardrail and one event, or None to stay silent."""
    from flow_run import read_project, relative

    tool = event.get("tool_name")
    tool_input = event.get("tool_input") or {}
    if not isinstance(tool, str) or not isinstance(tool_input, dict):
        return None
    root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or Path.cwd())
    if guardrail == "production-gate":
        from production_gate import refusal as gate

        project = read_project(root)
        if project is None:
            return None
        command = tool_input.get("command") if tool == "Bash" else None
        reason = gate(project, command=command if isinstance(command, str) else None, tool=tool)
        return reason and {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                  "permissionDecision": "deny",
                                                  "permissionDecisionReason": reason}}
    if tool not in EDIT_TOOLS:
        return None
    target = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not target:
        return None
    project = read_project(root)
    if project is None or guardrail not in project.hooks:
        return None
    path = Path(target) if Path(target).is_absolute() else root / target
    if guardrail in ("lint-after-edit", "plan-sync"):
        if guardrail == "lint-after-edit":
            from lint_after_edit import report as found_by
        else:
            from plan_sync import warning as found_by

        found = found_by(project, path)
        return found and {"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": found}}
    if guardrail == "lock-tests":
        from lock_tests import question

        asked = question(project, path)
        return asked and {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                                 "permissionDecision": "ask",
                                                 "permissionDecisionReason": asked}}
    if guardrail == "protect-paths":
        from protect_paths import refusal

        reason = refusal(project, path)
    elif guardrail == "stage-gate":
        from stage_gate import refusal

        reason = refusal(project, path)
    elif guardrail == "no-secrets":
        from no_secrets import refusal

        rel = relative(project, path)
        reason = refusal(rel, *edit_text(tool, tool_input, path)) if rel else None
    else:
        return None
    return reason and {"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                              "permissionDecision": "deny",
                                              "permissionDecisionReason": reason}}


def main(argv: list[str]) -> int:
    try:
        event = json.load(sys.stdin)
        if not isinstance(event, dict) or len(argv) != 2:
            return 0
        output = decide(argv[1], event)
        if output:
            print(json.dumps(output))
    except Exception:  # noqa: BLE001 — a hook that raises would block the session
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
