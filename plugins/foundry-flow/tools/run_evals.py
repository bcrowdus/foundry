#!/usr/bin/env python3
"""Run a project's own eval cases against its agent set-up, and fail below the pass rate it sets.

Usage, run from the project root, or from CI:

  python3 run_evals.py [<project root>] [--pass-rate 0.9] [--runs 3] [--jobs 1] [--case <name>]
                       [--eval-dir evals] [--model <model>]

An eval is a real task with the checks that say whether the agent did it acceptably (the playbook,
p.34-35). Each case is a folder under `<eval dir>/` holding `prompt.md`, a `graders/` folder of one
check per file, and an optional `scaffold.py` that sets the case up. The shape is the one this
repository's own plugin evals use, so a case reads the same in both places.

Why not `claude plugin eval`: it evaluates a plugin, and its run starts in a sandbox that loads
neither the project's `CLAUDE.md` nor its `.claude/` folder, so it cannot test the set-up a project
writes for itself (foundry-flow's flow run, `RUN.md`, *Stage 08 questions*). This script copies the
project into a scratch folder instead, without `.git` and without the eval folder (so a run cannot
read its own graders), runs the case's `scaffold.py` there, and runs `claude -p` in it with the
project's settings and none of the user's own, so the run is configured the way the project is.

Each case runs `--runs` times. A run's score is the share of its graders that passed; a case's
score is the average of its runs; a case passes when it scores 1.00. The pass rate is the share of
cases that pass. Each run's trace and a `summary.json` go to `<eval dir>/results/<time>/`, which
the project's `.gitignore` should leave out.

The graders it reads, each a Markdown file whose front matter names its `type`:

  regex       `pattern`, read as a Python regular expression, searched in a `target`: `trace` (the
              run's whole JSON trace, the default), `files` (the paths the run created or changed,
              one per line, less those the project's `.gitignore` ignores), or
              `{source: file, path: <path>}` (one file the run left). `match` is `contains` (the
              default) or `not_contains`; `flags` holds any of `i`, `s`, `m`.
  file_exists `path`: the run left that file.
  tool_used   `tool`, and optionally `input_match` (a pattern searched in the call's input), `min`
              (default 1) and `max`: how many matching calls the run made.

`allowed_tools` in `prompt.md` is the run's whole set of built-in tools: a tool not listed is not
there, so list `Skill` for a case that uses the project's skills and `Agent` for one that starts a
subagent. `disallowed_tools` takes a tool away from that set.

Any other grader type, such as `llm`, a grader missing a key its type needs, and a pattern that is
not a regular expression are refused before anything runs.

Exits 0 when the pass rate is met, 1 when it is not, and 2 when the cases cannot be run: no cases,
a grader this script does not read, or no `claude` command. Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

GRADER_TYPES = ("regex", "file_exists", "tool_used")
# The keys each grader type cannot do without.
REQUIRED = {"regex": ("pattern",), "file_exists": ("path",), "tool_used": ("tool",)}
FLAGS = {"i": re.I, "s": re.S, "m": re.M}


class CaseError(Exception):
    """A case this script cannot run as written."""


@dataclass
class Case:
    name: str
    folder: Path
    prompt: str
    settings: dict
    graders: list[tuple[str, dict]]


@dataclass
class RunResult:
    case: str
    number: int
    passed: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    changed: list[str] = field(default_factory=list)
    note: str = ""

    @property
    def score(self) -> float:
        total = len(self.passed) + len(self.failed)
        return len(self.passed) / total if total else 0.0


def parse_value(raw: str):
    """One front matter value: a quoted string, a number, a `[list]`, a `{map}`, or a bare word."""
    raw = raw.strip()
    if not raw:
        return ""
    if raw[0] == "'" and raw[-1] == "'" and len(raw) > 1:
        return raw[1:-1].replace("''", "'")
    if raw[0] == '"' and raw[-1] == '"' and len(raw) > 1:
        return json.loads(raw)
    if raw[0] == "[" and raw[-1] == "]":
        return [parse_value(item) for item in raw[1:-1].split(",") if item.strip()]
    if raw[0] == "{" and raw[-1] == "}":
        pairs = (item.split(":", 1) for item in raw[1:-1].split(",") if item.strip())
        return {key.strip(): parse_value(value) for key, value in pairs}
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    if re.fullmatch(r"-?\d+\.\d+", raw):
        return float(raw)
    return raw


def front_matter(path: Path) -> tuple[dict, str]:
    """A Markdown file's `---` front matter, one `key: value` per line, and the text after it."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}, text
    head, sep, body = text[3:].partition("\n---")
    if not sep:
        raise CaseError(f"{path}: its front matter has no closing ---")
    settings = {}
    for line in head.splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            key, colon, value = line.partition(":")
            if not colon:
                raise CaseError(f"{path}: cannot read front matter line {line!r}")
            settings[key.strip()] = parse_value(value)
    return settings, body.lstrip("\n")


def check_grader(path: Path, grader: dict) -> None:
    """Refuse a grader this script cannot grade, before any run is paid for."""
    kind = grader.get("type")
    if kind not in GRADER_TYPES:
        raise CaseError(f"{path}: grader type {kind!r} is not one run_evals.py reads "
                        f"({', '.join(GRADER_TYPES)})")
    missing = [key for key in REQUIRED[kind] if key not in grader]
    if missing:
        raise CaseError(f"{path}: a {kind} grader needs {', '.join(missing)}")
    for key in ("pattern", "input_match"):
        if key in grader:
            try:
                re.compile(str(grader[key]))
            except re.error as error:
                raise CaseError(f"{path}: its {key} is not a regular expression: {error}") from None
    target = grader.get("target", "trace")
    if kind == "regex" and target not in ("trace", "files") and not (
            isinstance(target, dict) and target.get("source") == "file" and "path" in target):
        raise CaseError(f"{path}: unknown target {target!r}")


def load_case(folder: Path) -> Case:
    """Read one case folder, refusing a grader this script cannot grade."""
    settings, prompt = front_matter(folder / "prompt.md")
    if not prompt.strip():
        raise CaseError(f"{folder / 'prompt.md'}: no prompt after the front matter")
    graders = []
    for path in sorted((folder / "graders").glob("*.md")):
        grader, _ = front_matter(path)
        check_grader(path, grader)
        graders.append((path.stem, grader))
    if not graders:
        raise CaseError(f"{folder}: no graders in graders/")
    return Case(folder.name, folder, prompt.strip(), settings, graders)


def snapshot(folder: Path) -> dict[str, str]:
    """Each file under the folder, outside `.git`, with a hash of its bytes."""
    found = {}
    for path in folder.rglob("*"):
        if path.is_file() and ".git" not in path.relative_to(folder).parts:
            found[path.relative_to(folder).as_posix()] = hashlib.sha1(path.read_bytes()).hexdigest()
    return found


def ignored_left_out(work: Path, paths: list[str]) -> list[str]:
    """The paths, less those the project's `.gitignore` ignores, such as a test run's cache files.

    Only where the copy is a git repository, as the example's `scaffold.py` makes it; otherwise the
    paths are returned as they are.
    """
    if not paths or not (work / ".git").exists():
        return paths
    try:
        done = subprocess.run(["git", "check-ignore", "--stdin"], cwd=work, input="\n".join(paths),
                              capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return paths
    ignored = set(done.stdout.splitlines())
    return [path for path in paths if path not in ignored]


def tool_calls(trace: str) -> list[tuple[str, str]]:
    """Each tool call in a `claude -p` stream-json trace: its name and its input as JSON text."""
    calls = []
    for line in trace.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        content = (event.get("message") or {}).get("content") if isinstance(event, dict) else None
        for item in content if isinstance(content, list) else []:
            if isinstance(item, dict) and item.get("type") == "tool_use":
                calls.append((str(item.get("name")), json.dumps(item.get("input"))))
    return calls


def grade(grader: dict, work: Path, trace: str, changed: list[str]) -> tuple[bool, str]:
    """Whether one grader passes on a finished run, and why it failed when it did not."""
    kind = grader["type"]
    if kind == "file_exists":
        return (work / grader["path"]).is_file(), f"{grader['path']} does not exist"
    if kind == "tool_used":
        pattern = re.compile(str(grader.get("input_match", "")))
        count = sum(1 for name, text in tool_calls(trace)
                    if name == grader["tool"] and pattern.search(text))
        low, high = int(grader.get("min", 1)), grader.get("max")
        ok = count >= low and (high is None or count <= int(high))
        return ok, f"{count} matching {grader['tool']} calls, wanted {low} to {high or 'any'}"
    target = grader.get("target", "trace")
    if target == "trace":
        text = trace
    elif target == "files":
        text = "\n".join(changed)
    elif isinstance(target, dict) and target.get("source") == "file":
        path = work / target["path"]
        if not path.is_file():
            return False, f"{target['path']} does not exist"
        text = path.read_text(encoding="utf-8", errors="replace")
    else:
        return False, f"unknown target {target!r}"
    flags = 0
    for letter in str(grader.get("flags", "")):
        flags |= FLAGS.get(letter, 0)
    found = re.search(str(grader["pattern"]), text, flags) is not None
    if grader.get("match", "contains") == "not_contains":
        return not found, "pattern found, and must not be"
    return found, "pattern not found"


def run_once(case: Case, number: int, root: Path, eval_dir: str, claude: str, model: str | None,
             out: Path) -> RunResult:
    """Copy the project, set the case up, run `claude -p`, and grade what the run did."""
    result = RunResult(case.name, number)
    with tempfile.TemporaryDirectory(prefix="run-evals-") as scratch:
        work = Path(scratch) / "project"
        left_out = {root / ".git", root / eval_dir}
        shutil.copytree(root, work, symlinks=True,
                        ignore=lambda folder, names: [name for name in names
                                                      if Path(folder) / name in left_out])
        scaffold = case.folder / "scaffold.py"
        if scaffold.is_file():
            done = subprocess.run([sys.executable, str(scaffold)], cwd=work, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace")
            if done.returncode != 0:
                result.failed = [name for name, _ in case.graders]
                result.note = f"scaffold.py exited {done.returncode}: {done.stderr.strip()[-300:]}"
                return result
        before = snapshot(work)
        command = [claude, "-p", "--output-format", "stream-json", "--verbose",
                   "--setting-sources", "project,local",
                   "--max-turns", str(case.settings.get("max_turns", 20))]
        if case.settings.get("allowed_tools"):
            allowed = [str(tool) for tool in case.settings["allowed_tools"]]
            # --allowedTools only approves the tools in advance; --tools makes them the run's
            # whole set of built-in tools, so a tool left off the list is not there at all.
            built_in = sorted({tool.split("(")[0] for tool in allowed
                               if not tool.startswith("mcp__")})
            command += ["--tools", ",".join(built_in), "--allowedTools", ",".join(allowed)]
        if case.settings.get("disallowed_tools"):
            command += ["--disallowedTools", ",".join(case.settings["disallowed_tools"])]
        if model:
            command += ["--model", model]
        try:
            done = subprocess.run(command, cwd=work, input=case.prompt, capture_output=True,
                                  text=True, encoding="utf-8", errors="replace",
                                  timeout=int(case.settings.get("timeout_seconds", 600)))
            trace = done.stdout
            if done.returncode != 0:
                result.note = f"claude exited {done.returncode}"
        except subprocess.TimeoutExpired as stopped:
            raw = stopped.stdout or ""
            trace = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
            result.note = "timed out"
        (out / f"{case.name}-run{number}.jsonl").write_text(trace, encoding="utf-8")
        after = snapshot(work)
        changed = ignored_left_out(work, sorted(path for path, digest in after.items()
                                                if before.get(path) != digest))
        result.changed = changed
        for name, grader in case.graders:
            ok, why = grade(grader, work, trace, changed)
            if ok:
                result.passed.append(name)
            else:
                result.failed.append(f"{name}: {why}")
    return result


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run a project's own eval cases.")
    parser.add_argument("root", nargs="?", default=".", help="the project root (default: .)")
    parser.add_argument("--pass-rate", type=float, default=0.9,
                        help="the share of cases that must score 1.00 (default: 0.9)")
    parser.add_argument("--runs", type=int, default=3, help="runs per case (default: 3)")
    parser.add_argument("--jobs", type=int, default=1, help="runs at once (default: 1)")
    parser.add_argument("--case", help="run only the case with this folder name")
    parser.add_argument("--eval-dir", default="evals", help="the cases' folder (default: evals)")
    parser.add_argument("--model", help="the model every run uses (default: claude's own)")
    args = parser.parse_args(argv[1:])

    root = Path(args.root).resolve()
    cases_folder = root / args.eval_dir
    claude = shutil.which("claude")
    if claude is None:
        print("no `claude` command on PATH; install Claude Code first", file=sys.stderr)
        return 2
    folders = sorted(path.parent for path in cases_folder.glob("*/prompt.md"))
    if args.case:
        folders = [folder for folder in folders if folder.name == args.case]
    try:
        cases = [load_case(folder) for folder in folders]
    except CaseError as error:
        print(error, file=sys.stderr)
        return 2
    if not cases:
        print(f"{cases_folder}: no case folders holding a prompt.md", file=sys.stderr)
        return 2

    out = cases_folder / "results" / datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(case, number) for case in cases
            for number in range(1, int(case.settings.get("runs", args.runs)) + 1)]
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(
            lambda job: run_once(job[0], job[1], root, args.eval_dir, claude, args.model, out),
            jobs))

    summary, passing = [], 0
    print(f"{'CASE':<40} SCORE  RUNS")
    for case in cases:
        runs = [result for result in results if result.case == case.name]
        score = sum(result.score for result in runs) / len(runs)
        passing += score == 1.0
        print(f"{case.name:<40} {score:.2f}   {', '.join(f'{r.score:.2f}' for r in runs)}")
        for result in runs:
            for reason in ([result.note] if result.note else []) + result.failed:
                print(f"    run {result.number}: {reason}")
        summary.append({"case": case.name, "score": round(score, 4),
                        "runs": [{"score": round(r.score, 4), "failed": r.failed, "note": r.note,
                                  "changed": r.changed}
                                 for r in runs]})
    rate = passing / len(cases)
    (out / "summary.json").write_text(json.dumps(
        {"pass_rate": round(rate, 4), "required": args.pass_rate, "cases": summary}, indent=2),
        encoding="utf-8")
    met = rate >= args.pass_rate
    print(f"\npass rate {rate:.2f}: {passing} of {len(cases)} cases scored 1.00; "
          f"required {args.pass_rate:.2f}: {'met' if met else 'NOT MET'}")
    print(f"traces and summary.json: {out}")
    return 0 if met else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
