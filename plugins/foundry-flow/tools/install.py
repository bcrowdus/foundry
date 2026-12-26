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
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
FLOW = Path("pipelines", "flow")
RECORD = FLOW / "factory.json"


def shipped(plugin: Path = PLUGIN) -> dict[str, bytes]:
    """The pipeline's own files, keyed by where they go in a project."""
    files = {}
    pipeline = plugin / "templates" / "pipeline"
    for path in sorted(pipeline.rglob("*.md")):
        files[(FLOW / path.relative_to(pipeline)).as_posix()] = path.read_bytes()
    for path in sorted((plugin / "tools" / "flow_pipeline").glob("*.py")):
        files[f"flow_pipeline/{path.name}"] = path.read_bytes()
    # Python's cache would otherwise count as uncommitted work and make the proof refuse.
    files["flow_pipeline/.gitignore"] = b"__pycache__/\n"
    return files


def version(plugin: Path = PLUGIN) -> str:
    return json.loads((plugin / ".claude-plugin" / "plugin.json").read_text("utf-8"))["version"]


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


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
        for name, data in files.items():
            path = root / name
            if not path.is_file():
                print(f"create {name}")
            elif path.read_bytes() != data:
                print(f"{'overwrite your edit to' if name in changed else 'update'} {name}")
        for name in sorted(set(known) - set(files)):
            if (root / name).is_file():
                print(f"remove {name}")
        for name in ("FLOW-RULES.md", "flow.json"):
            if not (root / FLOW / name).exists():
                print(f"create {(FLOW / name).as_posix()}")
        if record.get("version") != version(plugin) or not record_file.is_file():
            print(f"{'update' if record_file.is_file() else 'create'} {RECORD.as_posix()}")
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
    for name in sorted(set(known) - set(files)):
        (root / name).unlink(missing_ok=True)
    for name in ("FLOW-RULES.md", "flow.json"):
        target = root / FLOW / name
        if not target.exists():
            target.write_bytes((plugin / "templates" / name).read_bytes())
            print(f"wrote {(FLOW / name).as_posix()}")
    record_file.write_text(json.dumps(
        {"version": version(plugin), "files": {n: digest(d) for n, d in files.items()}},
        indent=2) + "\n", "utf-8")
    print(f"installed {len(files)} pipeline files, version {version(plugin)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
