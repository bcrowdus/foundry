#!/usr/bin/env python3
"""Put the change pipeline into a project, update it, or say whether it is behind.

    python3 install.py PROJECT            install or update
    python3 install.py PROJECT --plan     list what would be written, and write nothing
    python3 install.py PROJECT --check    report only: exit 0 current, 1 behind, changed or missing
    python3 install.py PROJECT --force    also overwrite files the project has edited

The pipeline's own files are recorded in `pipelines/flow/factory.json` with a hash each, so an
update never silently overwrites an edit. The project's files (`FLOW-RULES.md`, `flow.json`) are
written once and never touched again. Drops are never touched.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
FLOW = Path("pipelines", "flow")
RECORD = FLOW / "factory.json"
TOOLS = FLOW / "tools"
# The project's own once written: created only where absent, never recorded, changed or removed.
# Without `pipelines/__init__.py`, an installed Python package named `pipelines` would be imported
# in place of this folder.
DONE_LOG = (b"# Done log\n\n"
            b"To read a deleted drop, `git ls-tree -r --name-only <last commit> pipelines/flow/drops/` "
            b"lists its files and `git show <last commit>:<path>` opens one.\n\n"
            b"| Drop | Title | Type | Done | Last commit with the folder | Where the content went |\n"
            b"| --- | --- | --- | --- | --- | --- |\n")
PROJECT_FILES = {"pipelines/__init__.py": b"", "pipelines/.gitignore": b"__pycache__/\n",
                 "pipelines/flow/drops/index.md": DONE_LOG}
OLD_HOOK = "flow_pipeline.hook"
HOOK = "# change pipeline hook"
# The row earlier versions wrote; a project's rules are never rewritten, so the plan offers the new.
OLD_DIAGNOSING = "| Build | `mattpocock-skills:diagnosing-bugs` | Agent runs | `type: defect` drops. |"
# The review row as earlier versions wrote it, whatever its *Use*: it rules out a round 3 at `low`.
OLD_REVIEW = ("| `code-review` at `medium` |", "| Every change. Always name `medium`. |")
OLD_WORDING = "delete the row where it is absent."


def shipped(plugin: Path = PLUGIN) -> dict[str, bytes]:
    """The pipeline's own files, keyed by where they go in a project."""
    files = {}
    pipeline = plugin / "templates" / "pipeline"
    for path in sorted(pipeline.rglob("*.md")):
        files[(FLOW / path.relative_to(pipeline)).as_posix()] = path.read_bytes()
    for path in sorted((plugin / "tools" / "flow_pipeline").glob("*.py")):
        files[(TOOLS / path.name).as_posix()] = path.read_bytes()
    # The plain-words steps and their glossary lookup, so a stage needs no plugin to write one.
    files[(FLOW / "in-laymans-terms.md").as_posix()] = (
        plugin / "procedures" / "in-laymans-terms.md").read_bytes()
    files[(TOOLS / "glossary_terms.py").as_posix()] = (
        plugin / "tools" / "glossary_terms.py").read_bytes()
    # Python's cache would otherwise count as uncommitted work and make the proof refuse.
    files[(TOOLS / ".gitignore").as_posix()] = b"__pycache__/\n"
    return files


def version(plugin: Path = PLUGIN) -> str:
    return json.loads((plugin / ".claude-plugin" / "plugin.json").read_text("utf-8"))["version"]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def old_hook(root: Path) -> Path | None:
    """A commit hook of ours that needs replacing: it calls the scripts where they used to be, or
    would block a branch that does not have them."""
    res = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "hooks"],
                         capture_output=True, text=True, check=False)
    path = root / res.stdout.strip() / "pre-commit"
    if res.returncode or not path.is_file():
        return None
    text = path.read_text("utf-8", errors="replace")
    outdated = OLD_HOOK in text or (HOOK in text and "git cat-file -e" not in text)
    return path if outdated else None


def hidden_package(root: Path) -> str | None:
    """Where an installed Python package named `pipelines` is, if making `pipelines/__init__.py`
    would hide it from the project's top folder."""
    if (root / "pipelines" / "__init__.py").exists():
        return None
    code = ("import importlib.util as u\ns = u.find_spec('pipelines')\n"
            "print('' if s is None else next(iter(s.submodule_search_locations or []), s.origin))")
    with tempfile.TemporaryDirectory() as empty:  # so only installed packages are seen
        found = subprocess.run([sys.executable, "-c", code], cwd=empty, capture_output=True,
                               text=True, check=False).stdout.strip()
    if not found or Path(found).resolve() == (root / "pipelines").resolve():
        return None
    return found


def table_rows(text: str) -> dict[str, str]:
    """Table rows keyed by the first skill each one names."""
    rows: dict[str, str] = {}
    for line in text.splitlines():
        name = re.search(r"`/?([a-z][a-z0-9:-]*)`", line) if line.startswith("|") else None
        if name:
            rows.setdefault(name.group(1), line)
    return rows


def outdated_wording(root: Path) -> bool:
    """Whether the rules still say, as earlier versions did, to delete a skill's row."""
    path = root / FLOW / "FLOW-RULES.md"
    text = " ".join(path.read_text("utf-8", errors="replace").split()) if path.is_file() else ""
    return OLD_WORDING in text and f"{OLD_WORDING} Kept as it is." not in text


def to_ask(root: Path, plugin: Path = PLUGIN) -> list[str]:
    """The reviews and skills the project has not said yes or no to."""
    template = (plugin / "templates" / "FLOW-RULES.md").read_text("utf-8")
    stage, chosen = (template.index(h) for h in ("## Skills by stage", "## Reviews at Test"))
    path = root / FLOW / "FLOW-RULES.md"
    have = table_rows(path.read_text("utf-8", errors="replace")) if path.is_file() else {}
    # A first setup copies the stage skills in, so only a project's own file can lack one.
    offered = table_rows(template[stage if path.is_file() else chosen:])
    return [name for name in offered if name not in have or "{" in have[name]]


def old_glossary_label(root: Path) -> bool:
    """Whether the rules still call the project's glossary `Glossary`, as earlier versions did."""
    path = root / FLOW / "FLOW-RULES.md"
    lines = path.read_text("utf-8", errors="replace").splitlines() if path.is_file() else []
    return any(line.startswith("- **Glossary:**") and not line.endswith("Kept as it is.")
               for line in lines)


def unasked_docs_only(root: Path) -> bool:
    """Whether a project set up earlier was never asked which paths its gate does not read."""
    path = root / FLOW / "FLOW-RULES.md"
    return path.is_file() and "**Docs-only paths:**" not in path.read_text("utf-8",
                                                                          errors="replace")


def outdated_rows(root: Path) -> list[str]:
    """Skills whose row in the project's rules is still an earlier version's."""
    path = root / FLOW / "FLOW-RULES.md"
    lines = path.read_text("utf-8", errors="replace").splitlines() if path.is_file() else []
    found = ["mattpocock-skills:diagnosing-bugs"] if OLD_DIAGNOSING in lines else []
    if any(line.startswith(OLD_REVIEW[0]) and line.endswith(OLD_REVIEW[1]) for line in lines):
        found.append("code-review")
    return found


def drop_empty_folders(root: Path, removed: list[str]) -> None:
    """Delete the folders that removing files left with nothing but Python's cache."""
    for folder in sorted({(root / name).parent for name in removed}, reverse=True):
        for cached in folder.glob("__pycache__/*.pyc"):
            cached.unlink()
        for empty in (folder / "__pycache__", folder):
            if empty.is_dir() and not any(empty.iterdir()):
                empty.rmdir()


def main(argv: list[str] | None = None, plugin: Path = PLUGIN) -> int:
    ap = argparse.ArgumentParser(prog="install.py")
    ap.add_argument("project", type=Path)
    ap.add_argument("--plan", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    root = args.project
    if not root.is_dir():
        print(f"not a folder: {root}", file=sys.stderr)
        return 2
    inside = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-cdup"],
                            capture_output=True, text=True, check=False)
    if inside.returncode == 0 and inside.stdout.strip():
        print(f"refused: {root} is a subfolder of a repository; install at its top folder",
              file=sys.stderr)
        return 2
    record_file = root / RECORD
    record = json.loads(record_file.read_text("utf-8")) if record_file.is_file() else {}
    known: dict[str, str] = record.get("files", {})
    files = shipped(plugin)

    def edited(name: str) -> bool:
        path = root / name
        if not path.is_file():
            return False
        have = digest(path.read_bytes())
        return have != known.get(name) and have != digest(files.get(name, b""))

    changed = sorted(n for n in {*files, *known} if edited(n))
    if args.check:
        missing = sorted(n for n in files if not (root / n).is_file())
        have = record.get("version")
        if not have:
            print("not installed")
            return 1
        print(f"installed {have}, plugin {version(plugin)}")
        for label, names in (("edited here", changed), ("missing", missing)):
            for name in names:
                print(f"{label}: {name}")
        current = have == version(plugin) and not changed and not missing
        return 0 if current else 1
    if args.plan:
        hidden = hidden_package(root)
        if hidden:
            print(f"warning: an installed package named pipelines ({hidden}) can no longer be "
                  "imported from the project's top folder once pipelines/__init__.py is made")
        for name, data in files.items():
            path = root / name
            if not path.is_file():
                print(f"create {name}")
            elif path.read_bytes() != data:
                print(f"{'overwrite your edit to' if name in changed else 'update'} {name}")
        for name in sorted(set(known) - set(files)):
            if (root / name).is_file():
                print(f"remove {name}")
        for name in PROJECT_FILES:
            if not (root / name).exists():
                print(f"create {name}")
        if old_hook(root):
            print("replace the commit hook, which is out of date (a copy is kept)")
        for name in ("FLOW-RULES.md", "flow.json"):
            if not (root / FLOW / name).exists():
                print(f"create {(FLOW / name).as_posix()}")
        if record.get("version") != version(plugin) or not record_file.is_file():
            print(f"{'update' if record_file.is_file() else 'create'} {RECORD.as_posix()}")
        for name in to_ask(root, plugin):
            print(f"ask about {name}")
        if unasked_docs_only(root):
            print("ask about docs-only paths")
        for name in outdated_rows(root):
            print(f"offer the new row for {name}")
        if old_glossary_label(root):
            print("offer the new label for the project glossary line")
        if outdated_wording(root):
            print("offer the new wording above the skills table")
        return 0
    if changed and not args.force:
        print("refused: edited in this project, so an update would lose the edit:", file=sys.stderr)
        for name in changed:
            print(f"  {name}", file=sys.stderr)
        return 1
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    removed = sorted(set(known) - set(files))
    for name in removed:
        (root / name).unlink(missing_ok=True)
    drop_empty_folders(root, removed)
    for name, data in PROJECT_FILES.items():
        if not (root / name).exists():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes(data)
    for name in ("FLOW-RULES.md", "flow.json"):
        target = root / FLOW / name
        if not target.exists():
            target.write_bytes((plugin / "templates" / name).read_bytes())
            print(f"wrote {(FLOW / name).as_posix()}")
    record_file.write_text(json.dumps(
        {"version": version(plugin), "files": {n: digest(d) for n, d in files.items()}},
        indent=2) + "\n", "utf-8")
    print(f"installed {len(files)} pipeline files, version {version(plugin)}")
    if old_hook(root):
        done = subprocess.run([sys.executable, "-m", "pipelines.flow.tools.hook", "install"],
                              cwd=root, check=False)
        if done.returncode:
            return done.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
