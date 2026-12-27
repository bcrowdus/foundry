"""The one way this package runs git: a list of arguments, no shell, the result unchecked."""

from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(Exception):
    """git could not answer; the message is its first line of error output."""


def run(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          check=False, timeout=60)


def out(root: Path, *args: str) -> str:
    """git's output, or GitError when it failed."""
    res = run(root, *args)
    if res.returncode != 0:
        raise GitError((res.stderr.strip().splitlines() or ["no message"])[0])
    return res.stdout


def blob(root: Path, name: str) -> str:
    """A file's content as git holds it. A byte that is not UTF-8 is replaced, not raised."""
    res = subprocess.run(["git", "-C", str(root), "cat-file", "blob", name], capture_output=True,
                         check=False, timeout=60)
    return res.stdout.decode("utf-8", errors="replace")


def paths(root: Path, *args: str) -> list[str]:
    """The NUL-separated paths a git listing prints."""
    return [p for p in out(root, *args).split("\0") if p]


def uncommitted(root: Path) -> list[str]:
    """Every path that differs from HEAD, staged or not, untracked files included."""
    changed = paths(root, "diff", "--name-only", "--no-renames", "-z", "HEAD", "--")
    new = paths(root, "ls-files", "--others", "--exclude-standard", "-z")
    # Running these scripts makes Python's cache, which is never anyone's work.
    return changed + [p for p in new if "__pycache__" not in p.split("/")]
