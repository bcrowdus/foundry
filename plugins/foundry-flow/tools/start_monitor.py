#!/usr/bin/env python3
"""Start Maintain's `monitor` agent for a finding past 2σ, with only the tools its band allows.

Usage, from the project root, after `check_bands.py` has written its finding to a file:

  python3 start_monitor.py <project root> <finding file> [more claude arguments...]

Below 2σ it prints why there is nothing to start and exits 0: a reading past 1σ is only logged, and
`check_bands.py` has already logged it. Past 2σ or 3σ it:

1. refuses to start when a settings file Claude Code will read allows `Write`, `Edit`,
   `MultiEdit`, `NotebookEdit` or `Bash` for any file or command, since such a rule would let the
   agent write anywhere whatever is passed here. It reads the user's `settings.json` (in
   `CLAUDE_CONFIG_DIR` when set, otherwise `~/.claude/`) and the project's `.claude/settings.json`
   and `.claude/settings.local.json`; given `--setting-sources`, only the sources it names;
2. refuses to start when the working tree has changes, so nothing a person left is committed with
   the finding (RULES.md rule 8). Run the job in a clone kept for it, or on a CI runner;
3. names the new run `<date>-<metric>` under the workspace's `runs/`, and switches to a new branch,
   `maintain/<that name>`;
4. runs `claude -p` with the `foundry-flow:monitor` agent, in the `dontAsk` permission mode, so any
   tool call not allowed here is refused rather than asked about. It allows reading anywhere,
   writing only inside the new run's folder, and the tools the band names in the bands file. Past
   3σ it also allows each runbook the band's `routes` name, as `runbook:<name>`, when
   `FLOW-RULES.md` lists it under `## Runbooks` with the release manager's approval;
5. commits what the agent wrote, staging each changed path by name, then pushes the branch and opens
   a draft pull request where the project has an `origin` remote and the `gh` command. The draft
   pull request is the service owner's triage queue (playbook p.50, step 6). Where it cannot push,
   it says which branch holds the commit;
6. switches back to the branch it started on.

The agent never commits, pushes or opens a pull request itself: this script does, so the agent's
tools stay read-only outside its run folder (Brinn, 2026-12-02). Any arguments after the finding file
are passed on to `claude`, such as `--model` or `--plugin-dir`.

Exits 0 when there is nothing to start, or the monitor ran and its run was committed; 1 when the
monitor wrote no run, or the commit or the push failed; 2 when it could not start. Standard library
only.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

# A `__pycache__` folder written beside the copied scripts would leave the working tree changed,
# which the check below refuses, so this script writes none.
sys.dont_write_bytecode = True

from flow_run import read_project, read_runbooks, relative  # noqa: E402

AGENT = "foundry-flow:monitor"
STARTS = ("diagnose", "propose")
WRITE_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit", "Bash")
# What is left of a rule's pattern, once the prefixes below are taken off, when it reaches every file
# or command: `Edit(**)`, `Edit(//**)` (any absolute path), `Edit(~/**)`, `Bash(*)`, `Bash(:*)`.
OPEN_PREFIXES = ("//", "~/", "/", "./", ":")
OPEN_PATTERNS = ("", "*", "**", "**/*", "*/**")
READ_TOOLS = ("Read", "Grep", "Glob")


def split_tools(text: str) -> list[str]:
    """Each tool rule in a comma-separated list, keeping commas inside parentheses."""
    rules, depth, current = [], 0, ""
    for char in text:
        depth += (char == "(") - (char == ")")
        if char == "," and depth == 0:
            rules.append(current.strip())
            current = ""
        else:
            current += char
    rules.append(current.strip())
    return [rule for rule in rules if rule]


def tool_name(rule: str) -> str:
    """The tool a rule names: `Bash(gh run view *)` names `Bash`."""
    return rule.split("(", 1)[0].strip()


def open_pattern(pattern: str) -> bool:
    """True when a rule's pattern reaches every file or command, whatever prefix it is written with."""
    pattern = pattern.strip()
    stripped = True
    while stripped:
        stripped = False
        for prefix in OPEN_PREFIXES:
            if pattern.startswith(prefix):
                pattern, stripped = pattern[len(prefix):], True
    return pattern in OPEN_PATTERNS


def open_rules(path: Path) -> list[str]:
    """Each allow rule in a settings file that lets a writing tool reach any file or command."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    allowed = (data.get("permissions") or {}).get("allow") or [] if isinstance(data, dict) else []
    found = []
    for rule in allowed:
        if not isinstance(rule, str):
            continue
        match = re.fullmatch(r"\s*([A-Za-z]+)\s*(?:\((.*)\))?\s*", rule)
        if match and match.group(1) in WRITE_TOOLS and open_pattern(match.group(2) or ""):
            found.append(rule)
    return found


def settings_files(root: Path, extra: list[str]) -> list[Path]:
    """The settings files `claude` will read, as far as they can widen what the agent may do."""
    sources = ["user", "project", "local"]
    if "--setting-sources" in extra:
        index = extra.index("--setting-sources")
        named = extra[index + 1] if index + 1 < len(extra) else ""
        sources = [source.strip() for source in named.split(",") if source.strip()]
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    files = {"user": config / "settings.json", "project": root / ".claude" / "settings.json",
             "local": root / ".claude" / "settings.local.json"}
    return [files[source] for source in sources if source in files]


def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    """Run git in the project, capturing what it prints."""
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          check=check)


def slug(text: str) -> str:
    """A folder-name form of the metric: lower case, words joined by hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "metric"


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("usage: start_monitor.py <project root> <finding file> [more claude arguments...]",
              file=sys.stderr)
        return 2
    root, extra = Path(argv[1]).resolve(), argv[3:]
    try:
        finding = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
        band, action, metric = finding["band"], finding["action"], finding["metric"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as error:
        print(f"start_monitor: {argv[2]} is not a finding check_bands.py wrote: {error}",
              file=sys.stderr)
        return 2
    if action not in STARTS:
        print(f"start_monitor: nothing to start: {metric} is {band} ({finding.get('rule', '')}), "
              f"and its action is {action}.")
        return 0

    project = read_project(root)
    if project is None:
        print(f"start_monitor: {root}/CLAUDE.md has no ## Feature Flow block", file=sys.stderr)
        return 2
    widened = [(path, rules) for path in settings_files(root, extra) if (rules := open_rules(path))]
    if widened:
        for path, rules in widened:
            print(f"start_monitor: {path} allows {', '.join(rules)} for any file or command, so "
                  "the monitor could write outside its run folder.", file=sys.stderr)
        print("start_monitor: run the job under settings that do not, or pass "
              "--setting-sources naming only the sources that do not; nothing was started.",
              file=sys.stderr)
        return 2
    try:
        dirty = git(root, "status", "--porcelain").stdout.strip()
        start_branch = git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"start_monitor: git cannot be run in {root}: {error}", file=sys.stderr)
        return 2
    if dirty:
        print("start_monitor: the working tree has changes, so they could be committed with the "
              "finding (RULES.md rule 8); nothing was started:\n" + dirty, file=sys.stderr)
        return 2
    claude = shutil.which("claude")
    if claude is None:
        print("start_monitor: the claude command is not on PATH; nothing was started.",
              file=sys.stderr)
        return 2

    runs = project.workspace / "runs"
    name = f"{date.today().isoformat()}-{slug(metric)}"
    number = 1
    while (runs / (name if number == 1 else f"{name}-{number}")).exists():
        number += 1
    name = name if number == 1 else f"{name}-{number}"
    run_rel = relative(project, runs / name) or f"feature-run/runs/{name}"
    branch = f"maintain/{name}"

    allowed = list(READ_TOOLS) + [f"Edit({run_rel}/**)"]
    allowed += [rule for rule in split_tools(finding.get("tools") or "") if rule not in allowed]
    runbook_lines = []
    if action == "propose":
        runbooks, problems = read_runbooks(project)
        for problem in problems:
            print(f"start_monitor: a ## Runbooks entry is not used: {problem}", file=sys.stderr)
        listed = {book.name: book for book in runbooks}
        for route in finding.get("routes") or []:
            if not isinstance(route, str) or not route.startswith("runbook:"):
                continue
            book = listed.get(route.split(":", 1)[1].strip())
            if book is None:
                print(f"start_monitor: {route} is not under ## Runbooks with the release "
                      "manager's approval, so the monitor may not run it.", file=sys.stderr)
                continue
            if book.command.startswith("tool:"):
                allowed.append(book.command.split(":", 1)[1].strip())
            else:
                allowed.append(f"Bash({book.command})")
                allowed.append(f"Bash({book.command} *)")
            runbook_lines.append(f"- `{book.name}`: `{book.command}`, approved by "
                                 f"{book.approved_by}, release manager, {book.approved_on}")
    builtin = [name_ for name_ in dict.fromkeys(["Write"] + [tool_name(rule) for rule in allowed])
               if not name_.startswith("mcp__")]

    prompt = "\n".join([
        f"Follow close-loop for this finding. The new run's folder is `{run_rel}/`: write only "
        "inside it, except a proposed fix past 3σ. Do not commit, push or open a pull request; the "
        "job that started you does.",
        "",
        "Finding:",
        "```json",
        json.dumps(finding, indent=2, ensure_ascii=False),
        "```",
        "",
        "Runbooks you may run: " + ("\n" + "\n".join(runbook_lines) if runbook_lines else "none."),
    ])
    try:
        git(root, "switch", "-c", branch)
    except subprocess.CalledProcessError as error:
        print(f"start_monitor: cannot make branch {branch}: {error.stderr.strip()}", file=sys.stderr)
        return 2
    command = [claude, "-p", prompt, "--agent", AGENT, "--permission-mode", "dontAsk",
               "--tools", ",".join(builtin), "--allowedTools", *allowed, *extra]
    print(f"start_monitor: {metric} is {band}; starting {AGENT} on branch {branch}, "
          f"run folder {run_rel}/", flush=True)
    result = subprocess.run(command, cwd=root)
    print(f"start_monitor: the monitor exited {result.returncode}", flush=True)

    code = 0
    changed = [line[3:].strip().strip('"') for line in
               git(root, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()]
    if not (runs / name).is_dir():
        print(f"start_monitor: the monitor wrote no run folder at {run_rel}/.", file=sys.stderr)
        code = 1
    elif changed:
        git(root, "add", "--", *changed)
        message = f"Maintain: {metric} {band}, run {name}\n\n{finding.get('rule', '')}"
        commit = git(root, "commit", "-m", message, check=False)
        if commit.returncode != 0:
            print(f"start_monitor: the commit failed: {commit.stderr.strip()}", file=sys.stderr)
            code = 1
        else:
            print(f"start_monitor: committed on {branch}: " + ", ".join(changed))
            code = publish(root, branch, run_rel, metric, band)
    git(root, "switch", start_branch, check=False)
    return code


def publish(root: Path, branch: str, run_rel: str, metric: str, band: str) -> int:
    """Push the branch and open a draft pull request, where the project can; say what was done."""
    if "origin" not in git(root, "remote", check=False).stdout.split():
        print(f"start_monitor: no origin remote; the finding is on branch {branch}, not pushed.")
        return 0
    push = git(root, "push", "-u", "origin", branch, check=False)
    if push.returncode != 0:
        print(f"start_monitor: the push failed; the finding is on branch {branch}: "
              f"{push.stderr.strip()}", file=sys.stderr)
        return 1
    gh = shutil.which("gh")
    if gh is None:
        print(f"start_monitor: pushed {branch}; gh is not on PATH, so no pull request was opened.")
        return 0
    body = (f"Maintain found `{metric}` {band}. The new run is `{run_rel}/`: its `00_verify/"
            "verify.md` holds the diagnosis and `01_plan/intent.md` the next piece of work.\n\n"
            "The service owner triages it: fix now, schedule, or dismiss, written in the run's "
            "`RUN.md` *Decisions*.")
    opened = subprocess.run([gh, "pr", "create", "--draft", "--head", branch, "--title",
                             f"Maintain: {metric} {band}", "--body", body], cwd=root,
                            capture_output=True, text=True)
    if opened.returncode != 0:
        print(f"start_monitor: pushed {branch}; the pull request was not opened: "
              f"{opened.stderr.strip()}", file=sys.stderr)
        return 1
    print(f"start_monitor: opened a draft pull request: {opened.stdout.strip()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
