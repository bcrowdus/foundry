#!/usr/bin/env python3
"""The `no-secrets` guardrail: refuse a change that adds a credential to the project.

Usage: python3 no_secrets.py <project root> <file>...

A change is refused when its new text holds a credential pattern (`PATTERNS`) that the text it
replaces did not, so an edit near a credential already there is not blamed for it. A refusal names
the pattern and shows only the start of what matched, never the whole credential.

From the command line it reads each file whole. Claude Code runs it before an edit, through
`hooks/flow_hook.py`, on the edit's new text; git and CI run it on the lines a change adds, through
`guardrails.py`. Prints one refusal per file and exits 1 when any file is refused; prints nothing
and exits 0 otherwise, and also when the project has no `## Feature Flow` block or does not name
this hook on its `- **Hooks:**` line. Standard library only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from flow_run import read_project, relative

NAME = "no-secrets"

# A value that starts with one of `$ < { %` is a placeholder (`${DB_PASSWORD}`, `<token>`), not a
# credential, so the last two patterns skip it.
PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("an AWS access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("a private key", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")),
    ("a GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{22,})")),
    ("a Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("an Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("an OpenAI API key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{20,}")),
    ("a Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
    ("a Stripe live key", re.compile(r"\b[rs]k_live_[0-9A-Za-z]{20,}")),
    ("a password or secret written as a value", re.compile(
        r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token"
        r"|client[_-]?secret)\b[\"']?\s*[:=]\s*[\"'](?![$<{%])[^\"'\s]{8,}[\"']")),
    ("a password in a URL", re.compile(r"\b[a-z][a-z0-9+.-]*://[^/\s:@]+:(?![$<{%])[^/\s@]{3,}@")),
)


def found(text: str) -> set[tuple[str, str]]:
    """Each (pattern name, matched text) in `text`."""
    return {(name, match.group(0)) for name, pattern in PATTERNS for match in pattern.finditer(text)}


def masked(secret: str) -> str:
    """The first few characters of a match, enough to find it, never enough to use it."""
    return secret[:6] + "…" if len(secret) > 6 else "…"


def refusal(rel: str, new_text: str, old_text: str = "") -> str | None:
    """Why a change from `old_text` to `new_text` in `rel` is refused, or None when it may go ahead."""
    added = sorted(found(new_text) - found(old_text))
    if not added:
        return None
    named = "; ".join(f"{name} (`{masked(secret)}`)" for name, secret in added)
    return (
        f"{NAME}: the change to `{rel}` adds {named}. A credential is never written into the "
        "project: read it from the environment or the project's secret store. If this is not a "
        "credential, ask the technical lead how to proceed."
    )


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: no_secrets.py <project root> <file>...", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]))
    if project is None or NAME not in project.hooks:
        return 0
    refused = []
    for path in argv[2:]:
        file = Path(path) if Path(path).is_absolute() else project.root / path
        try:
            text = file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        reason = refusal(relative(project, file) or path, text)
        if reason:
            refused.append(reason)
    for reason in refused:
        print(reason)
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
