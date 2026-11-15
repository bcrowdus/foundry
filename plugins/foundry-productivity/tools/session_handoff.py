#!/usr/bin/env python3
"""Hand a session its handoff file, once, and say how it was found.

`procedures/session-handoff.md` is the procedure; this is only its delivery half, and it holds
nothing specific to one agent tool. Claude Code runs it through `hooks/session_handoff_hook.py` on
the session start that follows a clear. Any other runtime, or a person after a restart, runs it
directly:

  python3 tools/session_handoff.py [PROJECT_ROOT] [SESSION_NAME]

It reads `PROJECT_ROOT/.claude/session-handoff/SESSION_NAME.md`, or, with no name, the newest file
there that has not been used. It prints the file with the steps the new context must take, renames
it `.consumed` so it is not handed over twice, and exits 0. With no file it prints nothing and
exits 0. Standard library only.

Ported from the `dts7x-tooling` project's `scripts/session_handoff_hook.py`, itself ported from
ICM's. The runtime does not supply a session name today, so the newest unused file is the path that
runs, and the new context's name check is the safety net.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROCEDURE = "procedures/session-handoff.md"


def take(root: Path, session_name: str = "") -> tuple[str, str] | None:
    """The handoff text for this session, and how its file was chosen; None when there is none.

    The file is renamed `.consumed` before this returns, so a second call hands nothing over.
    """
    handoff = root / ".claude" / "session-handoff"
    if not handoff.is_dir():
        return None
    session_name = session_name.strip()
    if session_name:
        path = handoff / f"{session_name}.md"
        if not path.is_file():
            return None
        how = f"matched by the session name `{session_name}`"
    else:
        files = sorted(handoff.glob("*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not files:
            return None
        path = files[0]
        how = "the newest unused file; no session name was given"
    body = path.read_text(encoding="utf-8")
    path.rename(path.with_name(path.name + ".consumed"))
    return render(path.stem, path.relative_to(root), how, body), how


def render(name: str, where: Path, how: str, body: str) -> str:
    """The text the new context receives: what the file is, the two steps, then the file."""
    return (
        f"SESSION HANDOFF for **{name}**, from {where} ({how}; now .consumed). "
        f"Per foundry-productivity's {PROCEDURE}, *On the other side*:\n"
        f"1. Confirm this session's name. If it is not `{name}`, ask the person to rename this "
        f"session to `{name}`, and do nothing else until they have.\n"
        f"2. Read the files under '## Read first'. Check each item under '## In flight' against "
        f"the repository as it is now, since another session may have moved it after "
        f"`repo-head`. Then report in a few lines what you picked up and what is next.\n\n{body}"
    )


def main(argv: list[str]) -> int:
    root = Path(argv[0]) if argv else Path.cwd()
    name = argv[1] if len(argv) > 1 else ""
    try:
        taken = take(root, name)
    except OSError:
        return 0
    if taken:
        print(taken[0])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
