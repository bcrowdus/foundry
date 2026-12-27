"""The drop board and check.

Usage, from the project root:

    python3 -m pipelines.flow.tools.drops                 print the board, other branches' drops included
    python3 -m pipelines.flow.tools.drops check           check every drop; exit 1 on any problem
    python3 -m pipelines.flow.tools.drops new SLUG [--type feature|defect] [--from NAME]

`--from` accepts a post office entry (see `post.py`): its text fills the intent, and the entry is
deleted. The board lists what is waiting there, and the check warns of an entry it cannot read.

A drop is a folder `pipelines/flow/drops/drop-NNN-slug/`. A `card-NNN-slug` folder is read the same
way, so work begun under that name keeps its number.

What each status needs (a later status keeps the earlier needs, except `spec.md`, which only
Specified asks for, since Spec may be skipped):

    every drop  `intent.md` with a known `status:`, a `type:`, and a `## Done when` box
    Capturing, Specifying, Planning   `audit:` blank: an answer given for older documents is void
    Specified   `spec.md`
    Planned     `plan.md`
    Building    `adr:` names decision records that exist, or says `none, because ...`;
                `audit:` is `yes` or `no`, and with `yes` there is `playbook-audit.md`
    Testing     `test.md` with `## Proof`; every box that is not `manual:` has a command
    Tested      the proof holds: written by the proof runner for this drop, one passing block per
                box, and no later change outside the drop's documents
    Deployed    every box is ticked, each decision record is `accepted`, and where the project has
                release notes they hold a `card: <id>` line for the drop
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from . import config, git, intent, post

ROOT = Path(__file__).resolve().parents[3]
STAGES = ("Intent", "Spec", "Plan", "Build", "Test", "Deploy")
STAGE_OF = {
    "Capturing": "Intent", "Captured": "Intent",
    "Specifying": "Spec", "Specified": "Spec",
    "Planning": "Plan", "Planned": "Plan",
    "Building": "Build", "Built": "Build",
    "Testing": "Test", "Tested": "Test",
    "Deploying": "Deploy", "Deployed": "Deploy", "Done": "Deploy",
}
STATUSES = tuple(STAGE_OF)
TYPES = ("feature", "defect")
FOLDER = re.compile(r"^((?:drop|card)-(\d{3}))-[a-z0-9]+(?:-[a-z0-9]+)*$")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TEMPLATE = config.FLOW / "stages" / "01_intent" / "references" / "intent.md"
INDEX = config.DROPS / "index.md"
# Each document the person reads, and the status from which its plain copy is due.
PLAIN = (("intent", "Captured"), ("spec", "Specified"), ("plan", "Planned"))


@dataclass
class Drop:
    folder: str
    status: str = "?"
    type: str = "?"
    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)  # reported, never a failure
    elsewhere: bool = False  # read from the drop's own branch, not from this checkout
    branch: str = ""  # that branch's name, as `git switch` takes it
    unplain: list[str] = field(default_factory=list)  # documents with no plain copy

    @property
    def id(self) -> str:
        match = FOLDER.match(self.folder)
        return match.group(1) if match else self.folder


def reached(status: str, floor: str) -> bool:
    return STATUSES.index(status) >= STATUSES.index(floor)


def _read(path: Path) -> str | None:
    try:
        return path.read_text("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _decision_problems(status: str, answer: str, root: Path, cfg: config.Config) -> list[str]:
    if not answer:
        return [f"status {status} with no `adr:`; name the decision records, or write "
                "`none, because ...`"]
    if re.match(r"^none, because \S", answer):
        return []
    numbers = [n.strip() for n in answer.split(",")]
    if not all(re.fullmatch(r"\d{4}", n) for n in numbers):
        return [f"adr: {answer!r} is not record numbers (0001, 0002) or `none, because ...`"]
    problems = []
    for number in numbers:
        found = sorted((root / cfg.decision_records).glob(f"{number}-*.md"))
        if len(found) != 1:
            problems.append(f"adr {number}: {len(found)} files in {cfg.decision_records}")
        elif reached(status, "Deployed"):
            state = intent.front_matter(_read(found[0]) or "").get("status")
            if state not in ("accepted", "superseded") and not (state or "").startswith(
                    "superseded by"):
                problems.append(f"adr {number} is {state or 'without a status'}, not accepted")
    return problems


def _audit_problems(status: str, folder: Path, audit: str) -> list[str]:
    if status in ("Capturing", "Specifying", "Planning"):
        return [f"status {status} with `audit: {audit}`; make it blank"] if audit else []
    if not reached(status, "Building"):
        return []
    if audit not in ("yes", "no"):
        return [f"status {status} with `audit: {audit}`; ask the person, then write yes or no"]
    if audit == "yes" and not (folder / "playbook-audit.md").is_file():
        return [f"status {status} with `audit: yes` and no playbook-audit.md"]
    return []


def drop_branches(repo: Path) -> list[tuple[str, str]]:
    """(ref, folder name) for each local or fetched branch named for a drop, local ones first."""
    res = git.run(repo, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes")
    names = [(ref, ref.rsplit("/", 1)[-1]) for ref in res.stdout.split()]
    return [(ref, name) for ref, name in names if FOLDER.match(name)]


def _changed_since(repo: Path, inside: str, commit: str, staged: bool) -> list[str]:
    """Paths changed after the proof: in any commit since it, and not yet committed.

    For the commit hook (`staged`) that is whatever is staged. Otherwise uncommitted files count
    only while the drop's own folder is being changed, so unrelated work in progress is left out.
    No branch but the current one is read: a Deploy batch runs each proof again after merging."""
    log = git.out(repo, "-c", "core.quotePath=false", "log", "--name-only", "--no-renames", "-c",
                  "--format=", f"{commit}..HEAD", "--")
    changed = [line for line in log.splitlines() if line]
    if staged:
        changed += git.paths(repo, "diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD")
    elif git.out(repo, "status", "--porcelain", "--untracked-files=all", "--", inside).strip():
        changed += git.uncommitted(repo)
    return changed


def exempt(path: str, cfg: config.Config) -> bool:
    """A document of the pipeline: a change to it says nothing about the code."""
    folders = [config.DROPS.as_posix(), cfg.decision_records, cfg.knowledge, *cfg.not_stale]
    files = [cfg.release_notes, cfg.glossary, *cfg.not_stale]
    return (post.is_entry(path) or path in files
            or any(f and path.startswith(f.rstrip("/") + "/") for f in folders))


def _proof_problems(drop: Drop, folder: Path, root: Path, repo: Path, staged: bool,
                    cfg: config.Config, found: list[intent.Box]) -> list[str]:
    proof = intent.read_proof(_read(folder / "test.md") or "")
    if proof is None:
        return [f"status {drop.status} with no `## Proof` in test.md"]
    problems = [f"box {n} has no command" for n, box in enumerate(found, 1)
                if not box.manual and box.command is None]
    if not reached(drop.status, "Tested"):
        return problems
    rerun = f"run python3 -m pipelines.flow.tools.proof {drop.id}"
    if proof.commit is None or proof.drop != drop.id:
        return [*problems, f"the proof was not written for {drop.id}; {rerun}"]
    if len(proof.blocks) != len(found):
        return [*problems, f"the proof has {len(proof.blocks)} blocks for {len(found)} boxes; "
                f"{rerun}"]
    for n, (box, block) in enumerate(zip(found, proof.blocks), 1):
        if block.text != box.text:
            problems.append(f"proof block {n} is not box {n}'s text; {rerun}")
        elif box.manual and (block.result or "").strip() in ("", "not run"):
            problems.append(f"proof block {n} (manual) has no result")
        elif box.command is not None and block.exit != 0:
            problems.append(f"proof block {n} exited {block.exit}")
    if drop.status == "Done":  # finished: later work is not measured against it
        return problems
    inside = folder.relative_to(root).as_posix()
    branch = git.run(repo, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
    own = branch.rsplit("/", 1)[-1] == drop.folder  # `feature/drop-001-x` is its branch too
    if git.run(repo, "cat-file", "-e", f"{proof.commit}^{{commit}}").returncode != 0:
        outdated = f"proof commit {proof.commit} is not in this repository"
    else:
        stale = sorted({p for p in _changed_since(repo, inside, proof.commit, staged)
                        if not exempt(p, cfg)})
        if not stale:
            return problems
        outdated = f"stale proof, changed since: {', '.join(stale)}"
    if own:
        outdated += "; set the drop to `status: Testing` before changing code, then prove it again"
    else:
        outdated += f"; {rerun}"
    # A commit that has nothing to do with this drop is not held up by it.
    if staged and not own and not any(
            p.startswith(inside + "/") for p in git.paths(
                repo, "diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD")):
        drop.warnings.append(outdated)
        return problems
    return [*problems, outdated]


def check_drop(folder: Path, root: Path, cfg: config.Config, repo: Path,
               staged: bool) -> Drop:
    drop = Drop(folder.name)
    if not FOLDER.match(folder.name):
        drop.problems.append("folder name is not drop-NNN-slug")
    text = _read(folder / "intent.md")
    if text is None:
        drop.problems.append("no readable intent.md")
        return drop
    fields = intent.front_matter(text)
    if fields.get("status") not in STAGE_OF:
        drop.problems.append(f"status: {fields.get('status')!r} is not one of "
                             f"{', '.join(STATUSES)}")
        return drop
    drop.status = status = fields["status"]
    drop.type = fields.get("type", "")
    if drop.type not in TYPES:
        drop.problems.append(f"type: {drop.type!r} is not feature or defect")
    found = intent.boxes(text)
    if not found:
        drop.problems.append("intent.md has no `## Done when` box")
    if reached(status, "Captured") and any(
            box.text.startswith(("{", "manual: {")) for box in found):
        drop.problems.append("a `## Done when` box still holds the template's text")
    drop.problems += _audit_problems(status, folder, fields.get("audit", ""))
    for name, floor in PLAIN:
        if (reached(status, floor) and (folder / f"{name}.md").is_file()
                and not (_read(folder / f"{name}-plain.md") or "").strip()):
            drop.unplain.append(name)
            drop.warnings.append(f"no {name}-plain.md: write the plain copy of {name}.md "
                                 "(pipelines/flow/in-laymans-terms.md)")
    if status == "Specified" and not (folder / "spec.md").is_file():
        drop.problems.append("status Specified with no spec.md")
    if reached(status, "Planned") and not (folder / "plan.md").is_file():
        drop.problems.append(f"status {status} with no plan.md")
    if reached(status, "Building"):
        drop.problems += _decision_problems(status, fields.get("adr", ""), root, cfg)
    if reached(status, "Testing"):
        try:
            drop.problems += _proof_problems(drop, folder, root, repo, staged, cfg, found)
        except git.GitError as exc:
            drop.problems.append(f"cannot check the proof: {exc}")
    if reached(status, "Deployed"):
        unticked = sum(1 for box in found if not box.ticked)
        if unticked:
            drop.problems.append(f"status {status} with {unticked} unticked box(es)")
        if cfg.release_notes:
            notes = _read(root / cfg.release_notes) or ""
            if not re.search(rf"\bcard:\s*{re.escape(drop.id)}\b", notes):
                drop.problems.append(f"no `card: {drop.id}` in {cfg.release_notes}")
    return drop


def check_all(root: Path, repo: Path | None = None, staged: bool = False) -> list[Drop]:
    """Check the drops whose files are under `root`; git history is read from `repo`."""
    cfg = config.load(root)
    base = root / config.DROPS
    folders = sorted(p for p in base.iterdir() if p.is_dir()) if base.is_dir() else []
    drops = [check_drop(p, root, cfg, repo or root, staged) for p in folders]
    seen: dict[str, str] = {}
    for drop in drops:
        match = FOLDER.match(drop.folder)
        if match:
            first = seen.setdefault(match.group(2), drop.folder)
            if first != drop.folder:
                drop.problems.append(f"number {match.group(2)} is also used by {first}")
    return drops


def _on_ref(repo: Path, ref: str, path: Path) -> str:
    res = git.run(repo, "show", f"{ref}:./{path.as_posix()}")
    return res.stdout if res.returncode == 0 else ""


def next_number(root: Path) -> int:
    """One more than the highest number in this checkout or on any local or fetched branch."""
    base = root / config.DROPS
    names = [p.name for p in base.iterdir()] if base.is_dir() else []
    logs = [_read(root / INDEX) or ""]
    res = git.run(root, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes")
    for ref in res.stdout.split():
        listing = git.run(root, "ls-tree", "--name-only", ref, f"{config.DROPS.as_posix()}/")
        names += [ref.rsplit("/", 1)[-1], *(p.rsplit("/", 1)[-1]
                                             for p in listing.stdout.splitlines())]
        logs.append(_on_ref(root, ref, INDEX))
    used = [int(m.group(2)) for m in map(FOLDER.match, names) if m]
    used += [int(n) for n in re.findall(r"\b(?:drop|card)-(\d{3})\b", "\n".join(logs))]
    return max(used, default=0) + 1


def elsewhere(root: Path, local: list[Drop]) -> list[Drop]:
    """Open drops that are only on their own branch."""
    seen = {d.folder for d in local}
    done = set(re.findall(r"\b(?:drop|card)-\d{3}\b", _read(root / INDEX) or ""))
    found = []
    for ref, name in drop_branches(root):
        drop = Drop(name, elsewhere=True)
        if name in seen or drop.id in done:
            continue
        text = _on_ref(root, ref, config.DROPS / name / "intent.md")
        if text:
            seen.add(name)
            fields = intent.front_matter(text)
            drop.status, drop.type = fields.get("status", "?"), fields.get("type", "?")
            # `refs/heads/x` is `x`; `refs/remotes/origin/x` is `x`, which switch then tracks
            drop.branch = ref.split("/", 2 if ref.startswith("refs/heads/") else 3)[-1]
            found.append(drop)
    return found


def new_drop(root: Path, slug: str, kind: str | None = None, source: str | None = None) -> Path:
    if not SLUG.match(slug):
        raise ValueError("a slug is lower-case words joined by hyphens")
    template = (root / TEMPLATE).read_text("utf-8")
    entry = post.find(root, source) if source else None
    if entry:
        if entry.status == "declined":
            raise ValueError(f"{source} was declined; raise it again as a new entry")
        if not entry.part("Problem"):
            raise ValueError(f"nothing is written under `## Problem` in {source}")
        template = post.fill(template, entry)
        kind = kind or post.KINDS.get(entry.fields.get("kind", ""))
    folder = root / config.DROPS / f"drop-{next_number(root):03d}-{slug}"
    folder.mkdir(parents=True)
    text = re.sub(r"^type:.*$", f"type: {kind or 'feature'}", template, count=1, flags=re.M)
    (folder / "intent.md").write_text(text, "utf-8")
    if entry:
        (root / config.POST / f"{entry.name}.md").unlink()
    return folder


def board(drops: list[Drop]) -> str:
    if not drops:
        return "no drops\n"
    columns: dict[str, list[str]] = {stage: [] for stage in STAGES}
    other: list[str] = []
    for drop in drops:
        if drop.status not in STAGE_OF:
            other.append(f"{drop.id}: status ?")
            continue
        mark = "" if drop.status == "Done" else (" ○" if drop.status.endswith("ing") else " ●")
        columns[STAGE_OF[drop.status]].append(
            f"{drop.id}{mark}{' defect' if drop.type == 'defect' else ''}"
            f"{' ~' if drop.elsewhere else ''}")
    width = 18
    lines = ["".join(s.ljust(width) for s in STAGES).rstrip(),
             "".join(("-" * (width - 2)).ljust(width) for _ in STAGES).rstrip()]
    for row in range(max(len(c) for c in columns.values())):
        lines.append("".join((columns[s][row] if row < len(columns[s]) else "").ljust(width)
                             for s in STAGES).rstrip())
    bad = sum(1 for d in drops if d.problems)
    legend = "● waits on you   ○ agent working"
    if any(d.elsewhere for d in drops):
        legend += "   ~ on its own branch"
    if bad:
        legend += f"   {bad} with problems: python3 -m pipelines.flow.tools.drops check"
    notes = [f"{d.id}: no plain copy of {', '.join(f'{n}.md' for n in d.unplain)}"
             for d in drops if d.unplain]
    notes += [f"{d.id} is on its own branch; open it with: git switch {d.branch}"
              for d in drops if d.elsewhere]
    return "\n".join([*lines, *other, *notes, "", legend]) + "\n"


def new_options(args: list[str]) -> dict[str, str] | None:
    """The `--type` and `--from` of a `new` command; None where the arguments are wrong."""
    flags, values = args[::2], args[1::2]
    if (len(flags) != len(values) or len(set(flags)) != len(flags)
            or not set(flags) <= {"--type", "--from"}):
        return None
    options = dict(zip(flags, values))
    return options if options.get("--type", TYPES[0]) in TYPES else None


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    args = sys.argv[1:] if argv is None else argv
    usage = ("usage: python3 -m pipelines.flow.tools.drops "
             "[check | new SLUG [--type feature|defect] [--from NAME]]")
    options = new_options(args[2:]) if args[:1] == ["new"] and len(args) > 1 else None
    try:
        if options is not None:
            folder = new_drop(root, args[1], options.get("--type"), options.get("--from"))
            print(folder.relative_to(root).as_posix())
            return 0
        if args not in ([], ["check"]):
            print(usage, file=sys.stderr)
            return 2
        drops = check_all(root)
        if not args:
            print(board(drops + elsewhere(root, drops)), end="")
            waiting = post.listing(post.everywhere(root))
            if waiting:
                print(f"\n{waiting}")
            return 0
        entries = post.local(root)
    except (config.ConfigError, ValueError, OSError) as exc:
        print(f"drops: {exc}", file=sys.stderr)
        return 2
    code = report(drops)
    for entry in entries:  # a note that is not filled in never stops a commit
        for problem in entry.problems():
            print(f"post office {entry.name}: warning: {problem}", file=sys.stderr)
    return code


def report(drops: list[Drop]) -> int:
    """Print each drop's problems and warnings; 1 when there is a problem."""
    for drop in drops:
        print(f"{drop.folder}: {drop.status}, {len(drop.problems)} problem(s)")
        for problem in drop.problems:
            print(f"{drop.folder}: {problem}", file=sys.stderr)
        for warning in drop.warnings:
            print(f"{drop.folder}: warning: {warning}", file=sys.stderr)
    if not drops:
        print("no drops")
    return 1 if any(d.problems for d in drops) else 0


if __name__ == "__main__":
    sys.exit(main())
