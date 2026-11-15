#!/usr/bin/env python3
"""Claude Code's entry point for `tools/session_handoff.py`, run on SessionStart.

`hooks.json` runs this only on a session start whose source is `clear`; the check below repeats
that, so a fresh process, a resume or a compaction gets nothing. It reads the hook input from
stdin, finds the project from `CLAUDE_PROJECT_DIR` or the input's `cwd`, and wraps the handoff text
as additional context for the new session. The hook fires on the first prompt after /clear, not on
/clear itself.

It prints nothing and exits 0 when there is no file, or when anything goes wrong: a failing hook
would block /clear (RULES.md rule 9).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))


def main() -> int:
    try:
        from session_handoff import take

        event = json.load(sys.stdin)
        if not isinstance(event, dict) or event.get("source") != "clear":
            return 0
        root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or Path.cwd())
        taken = take(root, str(event.get("session_name") or ""))
        if not taken:
            return 0
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                                 "additionalContext": taken[0]}}))
    except Exception:  # noqa: BLE001 — a hook that raises would block /clear
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
