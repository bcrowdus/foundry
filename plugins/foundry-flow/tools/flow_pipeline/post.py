"""The post office: ideas and bugs waiting for the person to accept or decline them.

Usage, from the project root:

    python3 -m pipelines.flow.tools.post                          list what is waiting and declined
    python3 -m pipelines.flow.tools.post add NAME [--kind idea|bug]
    python3 -m pipelines.flow.tools.post decline NAME REASON

`python3 -m pipelines.flow.tools.drops new SLUG --from NAME` accepts one and starts a drop from it.

An entry is one file, `pipelines/flow/post-office/NAME.md`. The list reads this checkout and every
local or fetched branch, so an entry added on a drop's branch is seen before that branch is merged.
An entry deleted by a commit on any branch is left out, and one declined on any branch stays
declined.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from . import config, git, intent

ROOT = Path(__file__).resolve().parents[3]
KINDS = {"idea": "feature", "bug": "defect"}  # and the drop type each one starts
PRIORITIES = ("next", "later")
STATUSES = ("waiting", "declined")
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CONTRACT = "CONTEXT.md"
# The intent's headings an entry fills, apart from `## Done when`.
CARRIED = ("Problem", "Outcome", "Affected", "Open questions")


@dataclass
class Entry:
    name: str
    text: str
    branch: str = ""  # set when read from another branch and not in this checkout

    @property
    def fields(self) -> dict[str, str]:
        return intent.front_matter(self.text)

    @property
    def status(self) -> str:
        return self.fields.get("status", "")

    @property
    def title(self) -> str:
        found = re.search(r"^# (.+)$", self.text, re.M)
        return found.group(1).strip() if found else self.name

    def part(self, heading: str) -> str:
        """What is written under `## heading`; empty where it still holds the template's text."""
        body = intent.section(self.text, heading)
        written = "" if body is None else body.partition("\n")[2].strip()
        return "" if written.startswith("{") else written

    def problems(self) -> list[str]:
        fields, found = self.fields, []
        for key, allowed in (("kind", tuple(KINDS)), ("priority", PRIORITIES),
                             ("status", STATUSES)):
            if fields.get(key) not in allowed:
                found.append(f"{key}: {fields.get(key)!r} is not {' or '.join(allowed)}")
        if not self.part("Problem"):
            found.append("nothing is written under `## Problem`")
        if self.status == "declined" and not self.part("Declined"):
            found.append("declined with no reason under `## Declined`")
        return found


def is_entry(path: str) -> bool:
    """Whether `path`, from the project root, is an entry rather than a file of the pipeline's."""
    folder, _, name = path.rpartition("/")
    return folder == config.POST.as_posix() and name.endswith(".md") and name != CONTRACT


def local(root: Path) -> list[Entry]:
    """The entries in this checkout."""
    found = []
    base = root / config.POST
    for path in sorted(base.glob("*.md")) if base.is_dir() else []:
        if path.name != CONTRACT:
            found.append(Entry(path.stem, path.read_text("utf-8", errors="replace")))
    return found


def _listed(root: Path, ref: str) -> dict[str, str]:
    """name -> blob for each entry `ref` holds."""
    res = git.run(root, "ls-tree", "-z", ref, f"{config.POST.as_posix()}/")
    found = {}
    for line in res.stdout.split("\0") if res.returncode == 0 else []:
        meta, _, path = line.partition("\t")
        name = path.rsplit("/", 1)[-1]
        if path and name.endswith(".md") and name != CONTRACT:
            found[name[:-3]] = meta.split()[2]
    return found


def _deleted(root: Path, *revisions: str) -> set[str]:
    """Names of entries that a commit in `revisions` has deleted."""
    res = git.run(root, "log", *revisions, "--diff-filter=D", "--no-renames", "--format=",
                  "--name-only", "--", config.POST.as_posix())
    return {path.rsplit("/", 1)[-1][:-3] for path in res.stdout.split() if is_entry(path)}


def everywhere(root: Path) -> list[Entry]:
    """The entries of this checkout and of every branch, less the ones deleted."""
    # One still here but deleted on another branch was accepted there. One deleted in this
    # branch's own history and here again was put back, and counts.
    taken = _deleted(root, "--branches", "--remotes", "--not", "HEAD")
    found = {entry.name: entry for entry in local(root) if entry.name not in taken}
    # Deleted here and not yet committed counts as deleted.
    gone = (_deleted(root, "--branches", "--remotes", "HEAD")
            | (set(_listed(root, "HEAD")) - set(found)))
    res = git.run(root, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes")
    texts: dict[str, str] = {}
    for ref in res.stdout.split():
        for name, blob in _listed(root, ref).items():
            have = found.get(name)
            if name in gone and have is None:
                continue
            if blob not in texts:
                texts[blob] = git.run(root, "cat-file", "blob", blob).stdout
            other = Entry(name, texts[blob],
                          ref.split("/", 2 if ref.startswith("refs/heads/") else 3)[-1])
            if have is None:
                found[name] = other
            elif other.status == "declined" and have.status != "declined":
                found[name] = Entry(name, other.text, have.branch)
    return [found[name] for name in sorted(found)]


def waiting(entries: list[Entry]) -> list[Entry]:
    """Not declined, `next` before `later`, then oldest first."""
    return sorted((e for e in entries if e.status != "declined"),
                  key=lambda e: (e.fields.get("priority") != "next", e.fields.get("date", ""),
                                 e.name))


def listing(entries: list[Entry], declined: bool = False) -> str:
    """The waiting entries, and the declined ones when asked; empty with none."""
    def line(entry: Entry) -> str:
        fields = entry.fields
        mark = f" ~ {entry.branch}" if entry.branch else ""
        return (f"  {fields.get('priority', '?'):<6}{fields.get('kind', '?'):<6}"
                f"{entry.name}: {entry.title}{mark}")

    open_ones = waiting(entries)
    lines = [f"Post office: {len(open_ones)} waiting"] if open_ones else []
    lines += [line(entry) for entry in open_ones]
    if declined:
        closed = [e for e in entries if e.status == "declined"]
        lines += [f"Declined: {len(closed)}", *map(line, closed)] if closed else []
    return "\n".join(lines)


def find(root: Path, name: str) -> Entry:
    """The entry to change: it has to be in this checkout."""
    for entry in everywhere(root):
        if entry.name != name:
            continue
        if entry.branch:
            path = (config.POST / f"{name}.md").as_posix()
            raise ValueError(f"{name} is only on branch {entry.branch}; bring it here and commit "
                             f"it first: git checkout {entry.branch} -- {path}")
        return entry
    raise ValueError(f"no entry {name!r} in the post office")


def add(root: Path, name: str, kind: str) -> Path:
    if not NAME.match(name):
        raise ValueError("a name is lower-case words joined by hyphens")
    if name == CONTRACT[:-3].lower():  # one file with the contract where case is ignored
        raise ValueError(f"{name!r} is taken by the post office's own {CONTRACT}")
    template = (root / config.POST / "references" / f"{kind}.md").read_text("utf-8")
    # A name used before stays used: a deleted one would be hidden again.
    used = ({e.name for e in everywhere(root)} | {e.name for e in local(root)}
            | _deleted(root, "--branches", "--remotes", "HEAD"))
    number, free = 1, name
    while free in used:
        number += 1
        free = f"{name}-{number}"
    text = re.sub(r"^date:.*$", f"date: {date.today().isoformat()}", template, count=1, flags=re.M)
    path = root / config.POST / f"{free}.md"
    path.write_text(text.replace("{title}", name.replace("-", " ").capitalize()), "utf-8")
    return path


def decline(root: Path, name: str, reason: str) -> Path:
    entry = find(root, name)
    reason = " ".join(reason.split())
    if not reason:
        raise ValueError("a declined entry keeps its reason")
    if entry.status == "declined":
        raise ValueError(f"{name} is already declined")
    text, changed = re.subn(r"^status:.*$", "status: declined", entry.text, count=1, flags=re.M)
    if not changed:
        raise ValueError(f"{name} has no `status:` line")
    path = root / config.POST / f"{name}.md"
    path.write_text(f"{text.rstrip()}\n\n## Declined\n\n{date.today().isoformat()}: {reason}\n",
                    "utf-8")
    return path


def fill(intent_text: str, entry: Entry) -> str:
    """The intent template with what the entry already says written into it."""
    fields = entry.fields
    text = re.sub(r"^# .*$", lambda _: f"# {entry.title}", intent_text, count=1, flags=re.M)

    def put(heading: str, body: str) -> None:
        nonlocal text
        span = intent.section_span(text, heading)
        if span and body:
            rest = text[span[1]:]
            text = f"{text[:span[0]]}## {heading}\n\n{body}\n" + (f"\n{rest}" if rest else "")

    said = {heading: entry.part(heading) for heading in CARRIED}
    matters = entry.part("Why it matters")
    who = fields.get("raised_by") or "someone not recorded"
    said["Problem"] = "\n\n".join(filter(None, (
        said["Problem"], f"Why it matters: {matters}" if matters else "",
        f"From the post office: raised by {who} on {fields.get('date') or 'an unknown date'}.")))
    for heading, body in said.items():
        put(heading, body)
    boxes = []
    for line in entry.part("Done when").splitlines():
        item = re.sub(r"^\s*(?:[-*+] )?(?:\[[ xX]\] )?", "", line).strip()
        if not item:
            continue
        if line[:1].isspace() and boxes:
            boxes[-1] += f"\n      {item}"
        else:
            boxes.append(f"- [ ] {item}")
    put("Done when", "\n".join(boxes))
    return text


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        if not args:
            print(listing(everywhere(root), declined=True) or "the post office is empty")
            return 0
        if args[0] == "add" and (len(args) == 2 or (len(args) == 4 and args[2] == "--kind"
                                                    and args[3] in KINDS)):
            path = add(root, args[1], args[3] if len(args) == 4 else "idea")
        elif args[0] == "decline" and len(args) == 3:
            path = decline(root, args[1], args[2])
        else:
            print("usage: python3 -m pipelines.flow.tools.post [add NAME [--kind idea|bug] | "
                  "decline NAME REASON]", file=sys.stderr)
            return 2
    except (ValueError, OSError) as exc:
        print(f"post: {exc}", file=sys.stderr)
        return 2
    print(path.relative_to(root).as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(main())
