#!/usr/bin/env python3
"""Copy the git and CI guardrails into a project, write its git `pre-commit` hook, or say how they stand.

Usage, run from the plugin:

  python3 install_guardrails.py <project root> status     how the copies and the git hook stand
  python3 install_guardrails.py <project root> copy       copy the scripts in, or bring them up to date
  python3 install_guardrails.py <project root> git-hook   write the git pre-commit hook

Git and a CI machine cannot reach the plugin's install folder, whose path changes with each version,
so the scripts they run are copied into the project's workspace, `<workspace>/tools/`, with a
`VERSION` file holding the plugin version they came from (Brinn, 2026-11-15). `run_evals.py`, which
runs the project's own evals in CI, is copied with them for the same reason, and so are
`check_bands.py` and `start_monitor.py`, which Maintain's scheduled job runs. A plugin update does
not change the copies; `init-feature-run`, run again, uses `status` to find copies that are behind
and `copy` to replace them, on the person's yes.

`git-hook` writes `pre-commit` into the folder git reads hooks from (`core.hooksPath` when set). It
replaces a hook this script wrote and never one it did not: that case exits 1 and changes nothing.

Exits 0 on success, 1 when the git hook could not be written, and 2 when the project has no
`## Feature Flow` block or the arguments are wrong. Standard library only.
"""
from __future__ import annotations

import json
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from flow_run import Project, read_project, relative

TOOLS = Path(__file__).resolve().parent
PLUGIN_ROOT = TOOLS.parent
COPIED = ("flow_run.py", "no_secrets.py", "stage_gate.py", "production_gate.py", "guardrails.py",
          "run_evals.py", "check_bands.py", "start_monitor.py")
MARKER = "# foundry-flow guardrails: written by install_guardrails.py"

PRE_COMMIT = f'''#!/usr/bin/env python3
{MARKER}. Runs no-secrets and stage-gate
# on the staged change. Git runs a hook from the top of the working tree. To bring the scripts up to
# date, run foundry-flow's init-feature-run again.
import subprocess
import sys

sys.exit(subprocess.call([sys.executable, "{{guardrails}}", "pre-commit"]))
'''


def plugin_version() -> str:
    """The version in the plugin's `plugin.json`."""
    manifest = PLUGIN_ROOT / ".claude-plugin" / "plugin.json"
    return str(json.loads(manifest.read_text(encoding="utf-8")).get("version", "unknown"))


def hooks_folder(root: Path) -> Path | None:
    """The folder git reads hooks from, or None when the project is not a git repository."""
    try:
        out = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "hooks"],
                             capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    path = Path(out)
    return path if path.is_absolute() else root / path


def status(project: Project) -> int:
    """Print how each copy and the git hook stand."""
    target = project.workspace / "tools"
    shown = relative(project, target) or str(target)
    version_file = target / "VERSION"
    copied = version_file.read_text(encoding="utf-8").strip() if version_file.is_file() else None
    print(f"plugin version {plugin_version()}; copies in {shown}/: "
          + (f"version {copied}" if copied else "not copied"))
    for name in COPIED:
        copy = target / name
        if not copy.is_file():
            state = "missing"
        elif copy.read_bytes() == (TOOLS / name).read_bytes():
            state = "current"
        else:
            state = "behind or changed by hand: differs from the plugin's copy"
        print(f"  {name:<18} {state}")
    folder = hooks_folder(project.root)
    hook = folder / "pre-commit" if folder else None
    if hook is None:
        print("git pre-commit hook: not a git repository")
    elif not hook.is_file():
        print("git pre-commit hook: none")
    elif MARKER in hook.read_text(encoding="utf-8", errors="replace"):
        print("git pre-commit hook: written by foundry-flow")
    else:
        print("git pre-commit hook: another hook is there; foundry-flow's is not written")
    return 0


def copy(project: Project) -> int:
    """Copy each script and the VERSION file into the workspace's `tools/` folder."""
    target = project.workspace / "tools"
    target.mkdir(parents=True, exist_ok=True)
    for name in COPIED:
        shutil.copyfile(TOOLS / name, target / name)
        print(f"copied {relative(project, target / name)}")
    (target / "VERSION").write_text(plugin_version() + "\n", encoding="utf-8")
    print(f"wrote {relative(project, target / 'VERSION')}: {plugin_version()}")
    return 0


def git_hook(project: Project) -> int:
    """Write the git pre-commit hook that runs the copied `guardrails.py`."""
    folder = hooks_folder(project.root)
    if folder is None:
        print("not a git repository: no hook written", file=sys.stderr)
        return 1
    hook = folder / "pre-commit"
    if hook.is_file() and MARKER not in hook.read_text(encoding="utf-8", errors="replace"):
        print(f"{hook}: another pre-commit hook is there; nothing written. Add this line to it:\n"
              f"  python3 {relative(project, project.workspace / 'tools' / 'guardrails.py')} "
              "pre-commit", file=sys.stderr)
        return 1
    guardrails = relative(project, project.workspace / "tools" / "guardrails.py")
    folder.mkdir(parents=True, exist_ok=True)
    hook.write_text(PRE_COMMIT.replace("{guardrails}", str(guardrails)), encoding="utf-8")
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    print(f"wrote {hook}")
    return 0


def main(argv: list[str]) -> int:
    actions = {"status": status, "copy": copy, "git-hook": git_hook}
    if len(argv) != 3 or argv[2] not in actions:
        print("usage: install_guardrails.py <project root> status | copy | git-hook", file=sys.stderr)
        return 2
    project = read_project(Path(argv[1]).resolve())
    if project is None:
        print(f"{argv[1]}: its CLAUDE.md has no ## Feature Flow block; run init-feature-run first",
              file=sys.stderr)
        return 2
    return actions[argv[2]](project)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
