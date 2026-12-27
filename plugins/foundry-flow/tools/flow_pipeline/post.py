"""The post office: ideas and bugs waiting for the person to accept or decline them.

Usage, from the project root:

    python3 -m pipelines.flow.tools.post                          list what is waiting and declined
    python3 -m pipelines.flow.tools.post add NAME [--kind idea|bug]
    python3 -m pipelines.flow.tools.post decline NAME REASON

`python3 -m pipelines.flow.tools.drops new SLUG --from NAME` accepts one and starts a drop from it.

A waiting entry is one file, `pipelines/flow/post-office/NAME.md`. Declining writes it, with the
reason, to `declined/NAME.md`; accepting leaves a line in `accepted/NAME.md`. Both delete the entry.
The list reads this checkout and every local or fetched branch. A name in `accepted/` or `declined/`
on any of them is no longer waiting, even where a merge brings the entry's file back.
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
ACCEPTED, DECLINED = "accepted", "declined"
NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
CONTRACT = "CONTEXT.md"
# The intent's headings an entry fills, apart from `## Done when`.
CARRIED = ("Problem", "Outcome", "Affected", "Open questions")
PLACEHOLDER = re.compile(r"\{[A-Z][^{}]*\}")  # what a template leaves to be written
BROKEN = "\ufffd"  # what a byte that is not UTF-8 reads as


@dataclass
class Entry:
    name: str
    text: str
    declined: bool = False
    branch: str = ""  # set when read from another branch and not in this checkout

    @property
    def fields(self) -> dict[str, str]:
        return intent.front_matter(self.text)

    @property
    def title(self) -> str:
        found = re.search(r"^# (.+)$", self.text, re.M)
        return found.group(1).strip() if found else self.name

    def parts(self) -> list[tuple[str, str]]:
        """Everything written, as (heading, text) in order, a heading used twice listed twice.
        What stands before the first heading has the heading `""`. Templates' text is left out."""
        front = intent.FRONT.match(self.text)
        lines = self.text[front.end() if front else 0:].splitlines()
        found: list[tuple[str, list[str]]] = [("", [])]
        titled = False
        for line, outside in zip(lines, intent.outside_fences(lines)):
            if outside and line.startswith("## "):
                found.append((line[3:].strip(), []))
            elif outside and line.startswith("# ") and not titled:
                titled = True
            else:
                found[-1][1].append(line)
        result = []
        for heading, held in found:
            written = "\n".join(held).strip()
            if written and not PLACEHOLDER.fullmatch(written):
                result.append((heading, written))
        return result

    def part(self, heading: str) -> str:
        """What is written under `## heading`."""
        return "\n\n".join(text for name, text in self.parts() if name == heading)

    def problems(self) -> list[str]:
        fields, found = self.fields, []
        for key, allowed in (("kind", tuple(KINDS)), ("priority", PRIORITIES)):
            if fields.get(key) not in allowed:
                found.append(f"{key}: {fields.get(key)!r} is not {' or '.join(allowed)}")
        if BROKEN in self.text:
            found.append("not saved as UTF-8")
        if not self.part("Problem"):
            found.append("nothing is written under `## Problem`")
        if self.declined and not self.part("Declined"):
            found.append("declined with no reason under `## Declined`")
        return found


def is_entry(path: str) -> bool:
    """Whether `path`, from the project root, is an entry or the record of a decision on one, rather
    than a file of the pipeline's."""
    office = config.POST.as_posix()
    folder, _, name = path.rpartition("/")
    return (name.endswith(".md")
            and (folder == office and name != CONTRACT
                 or folder in (f"{office}/{ACCEPTED}", f"{office}/{DECLINED}")))


def _place(path: str) -> tuple[str, str]:
    """(the folder under the post office, "" for a waiting entry; the entry's name)."""
    inside = path[len(config.POST.as_posix()) + 1:]
    folder, _, name = inside.rpartition("/")
    return folder, name[:-3]


def _here(root: Path) -> dict[tuple[str, str], str]:
    """(folder, name) -> text for this checkout."""
    found = {}
    base = root / config.POST
    for path in sorted(base.rglob("*.md")) if base.is_dir() else []:
        name = path.relative_to(root).as_posix()
        if is_entry(name):
            found[_place(name)] = path.read_text("utf-8", errors="replace")
    return found


def local(root: Path) -> list[Entry]:
    """The waiting and declined entries in this checkout."""
    return [Entry(name, text, folder == DECLINED)
            for (folder, name), text in _here(root).items() if folder != ACCEPTED]


def warnings(root: Path) -> list[str]:
    """What is wrong with the entries in this checkout, for the check to print."""
    closed = {name: folder for folder, name in _here(root) if folder}
    found = []
    for entry in local(root):
        if not entry.declined and entry.name in closed:
            record = f"{closed[entry.name]}/{entry.name}.md"
            problems = [f"here and in {record}: if a merge brought this file back, delete it; if "
                        f"you restored it to undo the decision, delete {record} instead"]
        else:
            problems = entry.problems()
        found += [f"post office {entry.name}: warning: {problem}" for problem in problems]
    return found


def _branches(root: Path) -> list[tuple[str, dict[tuple[str, str], str]]]:
    """(branch, (folder, name) -> blob) for every local or fetched branch."""
    refs = git.run(root, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes")
    result = []
    for ref in refs.stdout.split():
        listed = git.run(root, "ls-tree", "-r", "-z", ref, f"{config.POST.as_posix()}/")
        found = {}
        for line in listed.stdout.split("\0") if listed.returncode == 0 else []:
            meta, _, path = line.partition("\t")
            if is_entry(path):
                found[_place(path)] = meta.split()[2]
        result.append((ref.split("/", 2 if ref.startswith("refs/heads/") else 3)[-1], found))
    return result


def everywhere(root: Path) -> tuple[list[Entry], set[str]]:
    """The waiting and declined entries of this checkout and of every branch, and every name ever
    used there."""
    # (folder, name) -> (text, the branch it was read from)
    found = {place: (text, "") for place, text in _here(root).items()}
    texts: dict[str, str] = {}
    for branch, listed in _branches(root):
        for place, blob in listed.items():
            if place not in found:
                if blob not in texts:
                    texts[blob] = git.blob(root, blob)
                found[place] = (texts[blob], branch)
    closed = {name for folder, name in found if folder}
    entries = []
    for (folder, name), (text, branch) in sorted(found.items(), key=lambda item: item[0][::-1]):
        if folder == DECLINED and (ACCEPTED, name) not in found:
            entries.append(Entry(name, text, True, branch))
        elif not folder and name not in closed:
            entries.append(Entry(name, text, False, branch))
    return entries, {name for _, name in found}


def waiting(entries: list[Entry]) -> list[Entry]:
    """Not declined, `next` before `later`, then oldest first."""
    return sorted((e for e in entries if not e.declined),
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
        closed = [e for e in entries if e.declined]
        lines += [f"Declined: {len(closed)}", *map(line, closed)] if closed else []
    return "\n".join(lines)


def find(root: Path, name: str) -> Entry:
    """The waiting entry to decide on, from this checkout or another branch."""
    entries, used = everywhere(root)
    for entry in entries:
        if entry.name == name:
            if entry.declined:
                raise ValueError(f"{name} was declined; raise it again as a new entry")
            if BROKEN in entry.text:
                raise ValueError(f"{name} is not saved as UTF-8; save it that way first")
            return entry
    if name in used:
        raise ValueError(f"{name} has already been accepted")
    raise ValueError(f"no entry {name!r} in the post office")


def _close(root: Path, name: str, folder: str, text: str) -> Path:
    """Record the decision and take the entry out of this checkout."""
    path = root / config.POST / folder / f"{name}.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, "utf-8")
    (root / config.POST / f"{name}.md").unlink(missing_ok=True)
    return path


def accept(root: Path, name: str, drop: str) -> Path:
    return _close(root, name, ACCEPTED, f"Accepted {date.today().isoformat()}: {drop}.\n")


def add(root: Path, name: str, kind: str) -> Path:
    if not NAME.match(name):
        raise ValueError("a name is lower-case words joined by hyphens")
    if name == CONTRACT[:-3].lower():  # one file with the contract where case is ignored
        raise ValueError(f"{name!r} is taken by the post office's own {CONTRACT}")
    template = (root / config.POST / "references" / f"{kind}.md").read_text("utf-8")
    used = everywhere(root)[1]  # a name used before stays used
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
    return _close(root, name, DECLINED, f"{entry.text.rstrip()}\n\n## Declined\n\n"
                                        f"{date.today().isoformat()}: {reason}\n")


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
    # What the intent has no heading for goes into its Problem, so that nothing written is lost.
    other = [f"### {heading}\n\n{body}" if heading else body for heading, body in entry.parts()
             if heading not in (*CARRIED, "Done when", "Why it matters")]
    matters = entry.part("Why it matters")
    who = fields.get("raised_by") or "someone not recorded"
    said["Problem"] = "\n\n".join(filter(None, (
        said["Problem"], f"Why it matters: {matters}" if matters else "",
        f"From the post office: raised by {who} on {fields.get('date') or 'an unknown date'}.",
        *other)))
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
            print(listing(everywhere(root)[0], declined=True) or "the post office is empty")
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
