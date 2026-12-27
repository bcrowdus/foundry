"""What the gate has already passed, so a commit need not run it again.

A line in the record is `HEAD tree settings time`: the gate, with these settings, passed on that
staged tree on top of that commit. A run is recorded only when the working tree was the staged tree
before and after it, because the gate reads the working tree. The record is one file for each
worktree, inside the git folder, and holds the last 50 lines. It is never committed.

Anything that leaves a doubt means the gate runs: a git error, no commit yet, or a record that
cannot be read.
"""

from __future__ import annotations

import hashlib
import json
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import config, git

RECORD = "flow-gate-pass"
KEEP = 50


@dataclass(frozen=True)
class Pass:
    head: str
    tree: str
    settings: str
    time: str


def settings_key(cfg: config.Config) -> str:
    """Changes when what a pass stands for changes."""
    text = json.dumps([cfg.gate, cfg.docs_gate, list(cfg.docs_only)])
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def staged(root: Path) -> tuple[str, str]:
    """(HEAD, the tree of the index being committed). GitError with no commit yet."""
    head = git.out(root, "rev-parse", "--verify", "-q", "HEAD").strip()
    return head, git.out(root, "write-tree").strip()


def clean(root: Path) -> bool:
    """Whether the working tree is the staged tree: nothing changed or new that is not staged, and
    no file git has been told not to look at."""
    if git.paths(root, "diff", "--name-only", "-z", "--ignore-submodules=none"):
        return False
    new = git.paths(root, "ls-files", "-z", "--others", "--exclude-standard")
    if any("__pycache__" not in p.split("/") for p in new):  # Python's cache is no one's work
        return False
    # `ls-files -v` marks an assume-unchanged file in lower case and a skipped one with `S`.
    return all(line[0] == "H" for line in git.paths(root, "ls-files", "-z", "-v"))


def snapshot(root: Path) -> tuple[str, str] | None:
    """The staged key when the working tree matches it, else None."""
    return staged(root) if clean(root) else None


def _path(root: Path) -> Path:
    return root / git.out(root, "rev-parse", "--git-path", RECORD).strip()


def read(root: Path) -> list[Pass]:
    """Oldest first; empty when there is no record or it cannot be trusted."""
    try:
        lines = _path(root).read_text("utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return []
    found = [line.split() for line in lines]
    if any(len(parts) != 4 for parts in found):
        return []
    return [Pass(*parts) for parts in found]


def _write(root: Path, passes: list[Pass]) -> None:
    path = _path(root)
    body = "".join(f"{p.head} {p.tree} {p.settings} {p.time}\n" for p in passes[-KEEP:])
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False,
                                     prefix=RECORD + ".") as tmp:
        tmp.write(body)
    Path(tmp.name).replace(path)


def add(root: Path, key: tuple[str, str], settings: str) -> None:
    when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    _write(root, [*read(root), Pass(*key, settings, when)])


def forget(root: Path, tree: str) -> None:
    """Drop every pass of a tree that has now failed."""
    passes = read(root)
    kept = [p for p in passes if p.tree != tree]
    if kept != passes:
        _write(root, kept)
