"""The drop board and check.

Usage, from the project root:

    python3 -m flow_pipeline.drops                 print the board, other branches' drops included
    python3 -m flow_pipeline.drops check           check every drop; exit 1 on any problem
    python3 -m flow_pipeline.drops new SLUG [--type feature|defect]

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

from . import config, git, intent

ROOT = Path(__file__).resolve().parent.parent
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


@dataclass
class Drop:
    folder: str
    status: str = "?"
    type: str = "?"
    problems: list[str] = field(default_factory=list)
    elsewhere: bool = False  # read from the drop's own branch, not from this checkout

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


def _log_paths(repo: Path, *revs: str) -> list[str]:
    out = git.out(repo, "-c", "core.quotePath=false", "log", "--name-only", "--no-renames", "-c",
                  "--format=", *revs, "--")
    return [line for line in out.splitlines() if line]


def _changed_since(folder: Path, root: Path, repo: Path, commit: str, staged: bool) -> list[str]:
    """Paths changed after the proof.

    On the drop's own branch every later commit counts. On another drop's branch only commits on
    this drop's own branch count: the other drop's work is not this one's. Elsewhere (a Deploy
    batch on the main branch) every later commit counts except those that arrived on the branch of
    another drop that is itself tested. Uncommitted changes count while the drop's folder is being changed; for the
    commit hook (`staged`), "uncommitted" means staged."""
    name, inside = folder.name, folder.relative_to(root).as_posix()
    current = git.run(repo, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip()
    branches = drop_branches(repo)
    own = [ref for ref, other in branches if other == name]
    if current == name:
        changed = _log_paths(repo, f"{commit}..HEAD")
    else:
        changed = [p for ref in own for p in _log_paths(repo, f"{commit}..{ref}")]
        if not (own and FOLDER.match(current)):
            peers = []
            for ref, other in branches:
                text = _read(folder.parent / other / "intent.md") if other != name else None
                status = intent.front_matter(text or "").get("status")
                if status in STAGE_OF and reached(status, "Tested"):
                    peers.append(f"^{ref}")
            changed += _log_paths(repo, "HEAD", f"^{commit}", *peers)
    if staged:
        pending = git.paths(repo, "diff", "--cached", "--name-only", "--no-renames", "-z", "HEAD")
        if any(p.startswith(inside + "/") for p in pending):
            changed += pending
    elif git.out(repo, "status", "--porcelain", "--untracked-files=all", "--", inside).strip():
        changed += git.uncommitted(repo)
    return changed


def _exempt(path: str, cfg: config.Config) -> bool:
    folders = [config.DROPS.as_posix(), cfg.decision_records, cfg.knowledge, *cfg.not_stale]
    files = [cfg.release_notes, cfg.glossary, *cfg.not_stale]
    return path in files or any(f and path.startswith(f.rstrip("/") + "/") for f in folders)


def _proof_problems(drop: Drop, folder: Path, root: Path, repo: Path, staged: bool,
                    cfg: config.Config, found: list[intent.Box]) -> list[str]:
    proof = intent.read_proof(_read(folder / "test.md") or "")
    if proof is None:
        return [f"status {drop.status} with no `## Proof` in test.md"]
    problems = [f"box {n} has no command" for n, box in enumerate(found, 1)
                if not box.manual and box.command is None]
    if not reached(drop.status, "Tested"):
        return problems
    rerun = f"run python3 -m flow_pipeline.proof {drop.id}"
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
    if git.run(repo, "cat-file", "-e", f"{proof.commit}^{{commit}}").returncode != 0:
        return [*problems, f"proof commit {proof.commit} is not in this repository"]
    stale = sorted({p for p in _changed_since(folder, root, repo, proof.commit, staged)
                    if not _exempt(p, cfg)})
    if stale:
        problems.append(f"stale proof, changed since: {', '.join(stale)}")
    return problems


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
            found.append(drop)
    return found


def new_drop(root: Path, slug: str, kind: str) -> Path:
    if not SLUG.match(slug):
        raise ValueError("a slug is lower-case words joined by hyphens")
    template = (root / TEMPLATE).read_text("utf-8")
    folder = root / config.DROPS / f"drop-{next_number(root):03d}-{slug}"
    folder.mkdir(parents=True)
    text = re.sub(r"^type:.*$", f"type: {kind}", template, count=1, flags=re.M)
    (folder / "intent.md").write_text(text, "utf-8")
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
        legend += f"   {bad} with problems: python3 -m flow_pipeline.drops check"
    return "\n".join([*lines, *other, "", legend]) + "\n"


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    args = sys.argv[1:] if argv is None else argv
    usage = "usage: python3 -m flow_pipeline.drops [check | new SLUG [--type feature|defect]]"
    try:
        if args[:1] == ["new"] and (len(args) == 2 or (len(args) == 4 and args[2] == "--type"
                                                       and args[3] in TYPES)):
            folder = new_drop(root, args[1], args[3] if len(args) == 4 else "feature")
            print(folder.relative_to(root).as_posix())
            return 0
        if args not in ([], ["check"]):
            print(usage, file=sys.stderr)
            return 2
        drops = check_all(root)
    except (config.ConfigError, ValueError, OSError) as exc:
        print(f"drops: {exc}", file=sys.stderr)
        return 2
    if not args:
        print(board(drops + elsewhere(root, drops)), end="")
        return 0
    return report(drops)


def report(drops: list[Drop]) -> int:
    """Print each drop's problems; 1 when there is any."""
    for drop in drops:
        print(f"{drop.folder}: {drop.status}, {len(drop.problems)} problem(s)")
        for problem in drop.problems:
            print(f"{drop.folder}: {problem}", file=sys.stderr)
    if not drops:
        print("no drops")
    return 1 if any(d.problems for d in drops) else 0


if __name__ == "__main__":
    sys.exit(main())
