#!/usr/bin/env python3
"""Load this session's handoff file by its name, or list the unused ones with the /rename for each.

The resume half of the session handoff (`procedures/session-handoff-resume.md`). The folder is
`.session-handoff/` in the project's main checkout (the parent of the git common dir), so a run from
a worktree reads the same folder as one from the main checkout. Outside a git repository it is the
folder in PROJECT_ROOT itself. The staleness checks read the checkout the handoff names in its
`worktree:` line, or the current one when it names none. It never reads stdin. Standard library only.

  python3 tools/session_handoff_resume.py NAME [PROJECT_ROOT]

PROJECT_ROOT defaults to the current working directory.

- `.session-handoff/NAME.md` exists: prints its verdict line, `verdict: auto` or
  `verdict: ask — {reasons}`, and the commits since its `repo-head:`, then the file, and renames it
  `NAME.md.consumed`. The resume procedure obeys the verdict.
- It does not: prints `no handoff named NAME`, then a table of the unused top-level `*.md`, newest
  first, each row with the `/rename {stem}` that takes it, or `no unused handoffs` when none is
  left. It reads no file body and renames nothing.

Exit codes: 0 on a load or a miss; 1 on a bad or missing name (nothing renamed).
"""

from __future__ import annotations

import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

# A commit hash as handoffs write it: 7 to 40 lower-case hex characters.
HASH = re.compile(r"[0-9a-f]{7,40}")


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run git in `root` with fixed arguments, no shell; a hang or a missing git is a failure."""
    cmd = ["git", "-C", str(root), *args]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(cmd, 1, "", str(exc))


def _git_error(res: subprocess.CompletedProcess[str]) -> str:
    """`git error: {first stderr line}`, for a reason."""
    return "git error: " + (res.stderr.strip().splitlines() or ["no message"])[0]


def handoff_folder(root: Path) -> Path:
    """`.session-handoff/` in the main checkout that holds `root`, or in `root` outside git."""
    res = _git(root, "rev-parse", "--git-common-dir")
    if res.returncode != 0 or not res.stdout.strip():
        return root / ".session-handoff"
    return (root / res.stdout.strip()).resolve().parent / ".session-handoff"


def checkout(root: Path) -> Path:
    """The top folder of the checkout or worktree that holds `root`; `root` itself outside git."""
    res = _git(root, "rev-parse", "--show-toplevel")
    top = res.stdout.strip()
    return Path(top).resolve() if res.returncode == 0 and top else root.resolve()


def _worktree(recorded: str, current: Path) -> tuple[Path, list[str]]:
    """The checkout to run the staleness checks in, and a reason when it is not the current one."""
    recorded = recorded.strip().strip("`")
    if not recorded:
        return current, []
    path = Path(recorded)
    if not path.is_dir():
        return current, [f"worktree {recorded} no longer exists"]
    if path.resolve() != current.resolve():
        return path, [f"written in {recorded}, resumed in {current}"]
    return path, []


def refused(name: str) -> bool:
    """True for a session name that is empty or could leave the folder (`/`, `\\`, `..`)."""
    return not name.strip() or "/" in name or "\\" in name or ".." in name


def unused(folder: Path) -> list[Path]:
    """The unconsumed `*.md` handoffs in `folder`, newest first; empty if the folder is missing."""
    if not folder.is_dir():
        return []
    files = [p for p in folder.glob("*.md") if p.is_file()]
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)


KINDS = ("role", "chain", "mid-stage", "adhoc")
HEADER_KEYS = ("session", "written", "repo-head", "worktree", "kind", "start", "record")
MAX_AGE_HOURS = 24


def parse(text: str) -> tuple[dict[str, str], dict[str, list[str]]]:
    """The header lines before the first `## ` heading, and each section's non-blank lines."""
    header: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    current = None
    for ln in text.splitlines():
        if ln.startswith("## "):
            current = ln[3:].strip()
            sections.setdefault(current, [])
        elif current is None:
            m = re.match(r"^([a-z-]+):\s*(.*?)\s*$", ln)
            if m and m.group(1) in HEADER_KEYS:
                header[m.group(1)] = m.group(2)
        elif ln.strip():
            sections[current].append(ln.strip())
    return header, sections


def read_first_path(entry: str) -> str | None:
    """The path of a `## Read first` entry, `:line` cut; None when it is not a path (no `/` and no
    file extension). An entry that opens with a backtick: the first backticked span. Otherwise the
    bare lead, the text before the template's `: ` separator (`- {path}: {why}`), so a path
    holding a space stays whole, or with no `: ` the first whitespace token; when that lead is not
    a path, the first backticked span (as in `- see` followed by a backticked path)."""
    entry = entry.lstrip("-* ").strip()
    span = re.search(r"`([^`]+)`", entry)
    if entry.startswith("`") and span:
        return _as_path(span.group(1))
    lead = entry.split(": ", 1)[0] if ": " in entry else (entry.split() or [""])[0]
    path = _as_path(lead)
    if path is None and span:
        return _as_path(span.group(1))
    return path


def _as_path(token: str) -> str | None:
    """`token` with any `:line` suffix cut, when it reads as a path; else None."""
    token = re.sub(r"(:\d+(-\d+)?)?:?$", "", token.strip())
    if "/" in token or re.search(r"\.\w+$", token):
        return token.removeprefix("./").rstrip("/")
    return None


def written_at(value: str) -> datetime | str:
    """`written:` as a UTC datetime, or the ask reason when it can't be read."""
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}(?::\d{2})?)\s*(Z?)", value.strip())
    if not m:
        return f"written: {value!r} unreadable"
    if not m.group(3):
        return f"written: {value} has no zone (want UTC with Z)"
    fmt = "%Y-%m-%d %H:%M:%S" if m.group(2).count(":") > 1 else "%Y-%m-%d %H:%M"
    return datetime.strptime(f"{m.group(1)} {m.group(2)}", fmt).replace(tzinfo=timezone.utc)


def touches(path: str, target: str) -> bool:
    """True when the repo path `path` is `target` or lies inside the folder `target`."""
    return path == target or path.startswith(target + "/")


def _header_reasons(header: dict[str, str], has_next: bool, now: datetime) -> list[str]:
    """Reasons from `start:`, `## Next`, `kind:` and `written:`."""
    reasons: list[str] = []
    kind, start = header.get("kind"), header.get("start")
    if start is None:
        reasons.append("no start:")
    elif start != "auto":
        reasons.append("start: ask" if start == "ask" else f"start: {start} is not auto or ask")
    if not has_next:
        reasons.append("no ## Next")
    if kind is not None and kind not in KINDS:
        reasons.append(f"unknown kind {kind}")
    elif kind == "mid-stage":
        reasons.append("kind mid-stage")
    if "written" in header:
        when = written_at(header["written"])
        if isinstance(when, str):
            reasons.append(when)
        else:
            hours = (now - when).total_seconds() / 3600
            if hours > MAX_AGE_HOURS:
                reasons.append(f"written {hours:.0f} hours ago, over {MAX_AGE_HOURS} hours")
    return reasons


def _watched(record: str | None, read_first: list[str]) -> tuple[list[str], list[str]]:
    """The paths a later commit must not touch, and a reason for each entry with no path."""
    watched = [record] if record else []
    reasons: list[str] = []
    for entry in read_first:
        path = read_first_path(entry)
        if path is None:
            reasons.append(f"## Read first entry with no path: {entry}")
        else:
            watched.append(path)
    return watched, reasons


def _commit_reasons(root: Path, head: str, watched: list[str]) -> tuple[list[str], list[str]]:
    """The commits since `head`, and a reason for each watched path one of them touches."""
    res = _git(root, "log", "--name-only", "--format=%x00%h %s", f"{head}..HEAD")
    if res.returncode != 0:
        return [], [_git_error(res)]
    commits: list[str] = []
    reasons: list[str] = []
    for block in res.stdout.split("\x00")[1:]:
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        commits.append(lines[0])
        sha = lines[0].split()[0]
        hit = sorted({w for w in watched for f in lines[1:] if touches(f, w)})
        reasons += [f"commit {sha} touches {w}" for w in hit]
    return commits, reasons


def _record_reasons(root: Path, record: str) -> list[str]:
    """A reason when a `chain` record has uncommitted changes."""
    res = _git(root, "status", "--porcelain", "--", record)
    if res.returncode != 0:
        return [_git_error(res)]
    return [f"record {record} has uncommitted changes"] if res.stdout.strip() else []


def verdict(text: str, root: Path, now: datetime) -> tuple[str, list[str]]:
    """`verdict: auto` or `verdict: ask — {reasons}`, and the commits since `repo-head:`.

    Ask when: `start:` is not `auto`, or no `## Next`, or the kind is
    `mid-stage`; `written:` is over 24 hours old or has no zone; a commit since `repo-head:` touches
    `record:` or a `## Read first` path, or an entry has no path; a `chain` record has uncommitted
    changes; the kind is not one of the four. A missing line skips its own check; a git error is a
    reason.
    """
    header, sections = parse(text)
    reasons = _header_reasons(header, bool(sections.get("Next")), now)
    root, worktree_reasons = _worktree(header.get("worktree", ""), root)
    reasons += worktree_reasons
    record = header.get("record", "").strip().strip("`").rstrip("/") or None
    watched, path_reasons = _watched(record, sections.get("Read first", []))
    reasons += path_reasons
    commits: list[str] = []
    head = header.get("repo-head", "").strip()
    if head and not HASH.fullmatch(head):
        reasons.append(f"repo-head: {head!r} is not a commit hash")
    elif head:
        commits, commit_reasons = _commit_reasons(root, head, watched)
        reasons += commit_reasons
    if header.get("kind") == "chain" and record:
        reasons += _record_reasons(root, record)
    line = "verdict: auto" if not reasons else "verdict: ask — " + "; ".join(reasons)
    return line, commits


def _load(path: Path, root: Path) -> None:
    """Print the verdict, the commits and the file, and rename the file `.consumed`."""
    body = path.read_text(encoding="utf-8")
    try:
        line, commits = verdict(body, root, datetime.now(timezone.utc))
    except (ValueError, OSError) as exc:  # a header that won't parse falls back to ask
        line, commits = f"verdict: ask — verdict failed: {type(exc).__name__}: {exc}", []
    print(line)
    if commits:
        print("commits since repo-head:")
        for c in commits:
            print(f"- {c}")
    print()
    path.rename(path.with_name(path.name + ".consumed"))
    print(f"session handoff {path.name}, now {path.name}.consumed\n")
    print(body, end="" if body.endswith("\n") else "\n")


def _list_unused(name: str, folder: Path) -> None:
    """Print the miss and the table of unused handoffs, each with its /rename."""
    print(f"no handoff named {name}")
    files = unused(folder)
    if not files:
        print("no unused handoffs")
        return
    print()
    print("| # | Session Handoff File | Session Rename |")
    print("|---|---|---|")
    for i, p in enumerate(files, 1):
        print(f"| {i} | {p.name} | /rename {p.stem} |")


def main(argv: list[str] | None = None) -> int:
    """Load this session's handoff by name, or list the unused ones (see the module docstring).

    Returns 0 on a load or a miss, 1 on a bad or missing name.
    """
    args = sys.argv[1:] if argv is None else argv
    if len(args) not in (1, 2):
        print("usage: session_handoff_resume.py NAME [PROJECT_ROOT]", file=sys.stderr)
        return 1
    name = args[0]
    if refused(name):
        print(f"refused name {name!r}: empty, or holds /, \\ or ..", file=sys.stderr)
        return 1
    root = Path(args[1]) if len(args) == 2 else Path.cwd()
    folder = handoff_folder(root)
    path = folder / f"{name}.md"
    if path.is_file():
        _load(path, checkout(root))
    else:
        _list_unused(name, folder)
    return 0


if __name__ == "__main__":
    sys.exit(main())
