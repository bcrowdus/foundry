"""The git pre-commit hook: the drop check, then the project's own gate.

    python3 -m flow_pipeline.hook install [--force]   write .git/hooks/pre-commit
    python3 -m flow_pipeline.hook status              exit 0 when the hook is in place
    python3 -m flow_pipeline.hook run                 what the hook runs

The gate is the `gate` command in `pipelines/flow/flow.json`; with none, only the drop check runs.
A hook this script did not write is left alone unless `--force` is given.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from . import config, drops, git

ROOT = Path(__file__).resolve().parent.parent
MARKER = "# flow_pipeline.hook"
SCRIPT = (f"#!/bin/sh\n{MARKER}\n"
          'cd "$(git rev-parse --show-toplevel)" || exit 1\n'
          "exec python3 -m flow_pipeline.hook run\n")


def hook_path(root: Path) -> Path:
    # A relative answer is relative to the folder git ran in.
    return root / git.out(root, "rev-parse", "--git-path", "hooks").strip() / "pre-commit"


def state(path: Path) -> str:
    if not path.is_file():
        return "missing"
    text = path.read_text("utf-8", errors="replace")
    if MARKER not in text:
        return "foreign"
    return "installed" if text == SCRIPT else "stale"


def run(root: Path) -> int:
    code = drops.main(["check"], root)
    if code:
        return code
    try:
        gate = config.load(root).gate
    except config.ConfigError as exc:
        print(f"hook: {exc}", file=sys.stderr)
        return 2
    return subprocess.run(["/bin/sh", "-c", gate], cwd=root, check=False).returncode if gate else 0


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["run"]:
        return run(root)
    if args not in (["status"], ["install"], ["install", "--force"]):
        print("usage: python3 -m flow_pipeline.hook install [--force] | status | run",
              file=sys.stderr)
        return 2
    try:
        path = hook_path(root)
    except git.GitError as exc:
        print(f"hook: {exc}", file=sys.stderr)
        return 2
    found = state(path)
    if args == ["status"]:
        print(f"{found}: {path}")
        return 0 if found == "installed" else 1
    if found == "foreign" and "--force" not in args:
        print(f"refused: {path} was not written here; read it, then use --force")
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(SCRIPT, "utf-8")
    path.chmod(0o755)
    print(f"installed: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
