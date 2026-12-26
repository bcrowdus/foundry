"""The git pre-commit hook: the drop check, then the project's own gate.

The drop check reads the staged files. The gate runs in the working tree. A stale proof refuses a
commit only when the commit touches that drop's folder or is on that drop's own branch; otherwise
it is a warning. `drops check` is always strict.

    python3 -m pipelines.flow.tools.hook install [--force]   write .git/hooks/pre-commit
    python3 -m pipelines.flow.tools.hook status              exit 0 when the hook is in place
    python3 -m pipelines.flow.tools.hook run                 what the hook runs
    python3 -m pipelines.flow.tools.hook commit -m MSG       commit what is staged, checked either way

The gate is the `gate` command in `pipelines/flow/flow.json`; with none, only the drop check runs.
A hook this script did not write is left alone unless `--force` is given. Any hook that is replaced,
ours included, is first copied beside the new one. On a branch without these scripts the hook
warns and lets the commit through. With no hook of ours, `commit` runs the check and gate itself.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import config, drops, git

ROOT = Path(__file__).resolve().parents[3]
MARKER = "# change pipeline hook"
OLD_MARKER = "# flow_pipeline.hook"  # written when the scripts sat at the project root
SCRIPT = (f"#!/bin/sh\n{MARKER}\n"
          'cd "$(git rev-parse --show-toplevel)" || exit 1\n'
          # git runs one hook for every branch, and some branches do not have the pipeline.
          'if [ ! -f pipelines/flow/tools/hook.py ] &&'
          ' ! git cat-file -e :pipelines/flow/tools/hook.py 2>/dev/null; then\n'
          '  echo "pipeline hook: warning: nothing checked, this branch has no pipelines/flow/tools/;'
          ' merge the branch that has the pipeline" >&2\n'
          '  exit 0\n'
          'fi\n'
          "exec python3 -m pipelines.flow.tools.hook run\n")


def hook_path(root: Path) -> Path:
    # A relative answer is relative to the folder git ran in.
    return root / git.out(root, "rev-parse", "--git-path", "hooks").strip() / "pre-commit"


def state(path: Path) -> str:
    if not path.is_file():
        return "missing"
    text = path.read_text("utf-8", errors="replace")
    if MARKER not in text and OLD_MARKER not in text:
        return "foreign"
    return "installed" if text == SCRIPT else "stale"


def check_staged(root: Path) -> int:
    """The drop check against what is about to be committed."""
    with tempfile.TemporaryDirectory() as tmp:
        snapshot = Path(tmp)

        def export(*wanted: str) -> None:
            files = git.paths(root, "ls-files", "-z", "--", *wanted)
            if files:
                git.out(root, "checkout-index", "-f", f"--prefix={tmp}/", "--", *files)

        export(config.FLOW.as_posix())
        cfg = config.load(snapshot)
        export(*(p for p in (cfg.decision_records, cfg.release_notes) if p))
        return drops.report(drops.check_all(snapshot, repo=root, staged=True))


def run_gate(root: Path, gate: str) -> int:
    """The gate, without git's hook variables: a gate that makes its own repositories must not
    be pointed at this one.

    `git commit -a` and `git commit <paths>` build what they commit in a second index, which a gate
    reading staged files has to see. The gate is given a copy of it, so nothing the gate does can
    reach the real one."""
    local = set(git.out(root, "rev-parse", "--local-env-vars").split())
    env = {k: v for k, v in os.environ.items() if k not in local}
    with tempfile.TemporaryDirectory() as tmp:
        index = os.environ.get("GIT_INDEX_FILE")
        if index:
            usual = root / git.out(root, "rev-parse", "--git-dir").strip() / "index"
            if (root / index).resolve() != usual.resolve():
                env["GIT_INDEX_FILE"] = shutil.copy(root / index, Path(tmp) / "index")
        return subprocess.run(["/bin/sh", "-c", gate], cwd=root, env=env, check=False).returncode


def run(root: Path) -> int:
    try:
        code = check_staged(root)
        if code:
            return code
        gate = config.load(root).gate
        return run_gate(root, gate) if gate else 0
    except (config.ConfigError, git.GitError, OSError) as exc:
        print(f"hook: {exc}", file=sys.stderr)
        return 2


def commit(root: Path, messages: list[str]) -> int:
    """Commit what is staged. git runs our hook when it is in place; otherwise check here."""
    try:
        hooked = state(hook_path(root)) == "installed"
    except git.GitError as exc:
        print(f"hook: {exc}", file=sys.stderr)
        return 2
    if not hooked:
        code = run(root)
        if code:
            return code
    args = [part for message in messages for part in ("-m", message)]
    return subprocess.run(["git", "-C", str(root), "commit", *args], check=False).returncode


def keep(path: Path) -> Path:
    """Copy a hook that is about to be replaced to the first free `.bak` name."""
    number, saved = 1, path.with_name(path.name + ".bak")
    while saved.exists():
        number, saved = number + 1, path.with_name(f"{path.name}.bak{number + 1}")
    saved.write_bytes(path.read_bytes())
    saved.chmod(path.stat().st_mode)
    return saved


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["run"]:
        return run(root)
    if args[:1] == ["commit"] and len(args) > 1 and len(args) % 2 == 1 and all(
            flag == "-m" for flag in args[1::2]):
        return commit(root, args[2::2])
    if args not in (["status"], ["install"], ["install", "--force"]):
        print("usage: python3 -m pipelines.flow.tools.hook install [--force] | status | run | "
              "commit -m MSG", file=sys.stderr)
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
    if found in ("foreign", "stale"):  # stale may hold lines someone added
        print(f"kept the old hook: {keep(path)}")
    path.write_text(SCRIPT, "utf-8")
    path.chmod(0o755)
    print(f"installed: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
