#!/usr/bin/env python3
"""What every foundry-flow script reads the same way: a run's `RUN.md`, and the project's settings.

Not run on its own. `run_status.py` and the guardrails import it, so the status report and the
`stage-gate` hook read approvals through the one function, `read_approvals`, and cannot disagree
about whether a stage is approved.

`lock_tests.py` and `plan_sync.py` find the runs still being built, and what their `plan.md` lists,
through `building_runs`.

The project's settings come from its `CLAUDE.md`: the `## Feature Flow` block names the workspace,
the project's rules file and the hooks turned on; the `## Verifying your work` section names the
formatter and the linter. The protected paths and the production steps are listed in the project's
`FLOW-RULES.md`, under `## Protected paths` and `## Production steps`, and the runbooks the release
manager approved in advance under `## Runbooks`, read by `read_runbooks`. Standard library only.
"""
from __future__ import annotations

import fnmatch
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

STAGES: tuple[tuple[str, str], ...] = (
    ("00_verify", "verify.md"),
    ("01_plan", "intent.md"),
    ("02_design", "spec.md"),
    ("03_build", "plan.md"),
    ("04_test", "evidence.md"),
    ("05_deploy", "review.md"),
)

# Each approval the flow uses: what is approved, the stage it belongs to, and who gives it (rule 4).
APPROVALS: dict[str, tuple[str, str]] = {
    "plan": ("03_build", "technical lead"),
    "merge": ("05_deploy", "technical lead"),
    "production": ("05_deploy", "release manager"),
}

# The approvals each tier keeps (rule 4). High-risk work is tier L whatever its size.
TIER_KEEPS: dict[str, tuple[str, ...]] = {
    "S": ("merge", "production"),
    "M": ("plan", "merge", "production"),
    "L": ("plan", "merge", "production"),
}

# The names a project's `- **Hooks:**` line may hold.
HOOKS = ("protect-paths", "lint-after-edit", "no-secrets", "stage-gate", "lock-tests", "plan-sync",
         "production-gate")

RECORDED_AS = ("merge:", "review closed:", "message:")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
TIER_RE = re.compile(r"^- \*\*Tier:\*\*\s*(\S+)", re.M)
RISK_RE = re.compile(r"^- \*\*Risk:\*\*\s*(\S+)", re.M)
BACKTICK_RE = re.compile(r"`([^`]+)`")


def section(text: str, heading: str) -> str:
    """The body of one `## ` section, or '' when the text has none."""
    parts = re.split(rf"^## {re.escape(heading)}\s*$", text, maxsplit=1, flags=re.M)
    return re.split(r"^## ", parts[1], maxsplit=1, flags=re.M)[0] if len(parts) == 2 else ""


def table_rows(body: str) -> list[list[str]]:
    """The cells of each row of the first table in `body`, without its header and divider."""
    rows = [line for line in body.splitlines() if line.strip().startswith("|")]
    return [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in rows[2:]]


def read_approvals(text: str) -> tuple[dict[str, str], list[str]]:
    """The approvals recorded, keyed by what they approve, and a problem line for each bad row."""
    found: dict[str, str] = {}
    problems: list[str] = []
    rows = [line for line in section(text, "Approvals").splitlines() if line.strip().startswith("|")]
    for line in rows[2:]:  # the first two are the header and its divider
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 7:
            problems.append(f"has {len(cells)} cells, not 7: {line.strip()}")
            continue
        _, stage, approves, who, role, when, recorded = cells
        expected = APPROVALS.get(approves)
        if expected is None:
            problems.append(f"approves '{approves}', not one of {', '.join(APPROVALS)}: {line.strip()}")
            continue
        if stage != expected[0]:
            problems.append(f"'{approves}' belongs to {expected[0]}, not '{stage}': {line.strip()}")
            continue
        if role != expected[1]:
            problems.append(f"'{approves}' is given by the {expected[1]}, not '{role}': {line.strip()}")
            continue
        if not who:
            problems.append(f"names nobody in Who: {line.strip()}")
            continue
        try:
            date.fromisoformat(when)
        except ValueError:
            problems.append(f"date '{when}' is not YYYY-MM-DD: {line.strip()}")
            continue
        if not recorded.startswith(RECORDED_AS) or not recorded.split(":", 1)[1].strip():
            problems.append(
                f"'Recorded as' must start with {', '.join(RECORDED_AS)} and say where: {line.strip()}"
            )
            continue
        found[approves] = f"{who}, {when}"
    return found, problems


def tier_of(text: str) -> str | None:
    """The run's tier, S, M or L, or None while Design has not set it. High-risk counts as L."""
    risk = RISK_RE.search(text)
    if risk and risk.group(1).lower().startswith("high"):
        return "L"
    tier = TIER_RE.search(text)
    value = tier.group(1).strip("*.,") if tier else ""
    return value if value in TIER_KEEPS else None


def stage_done(text: str, stage: str) -> bool:
    """True when the stage's row in the run's *Stages* table has a `YYYY-MM-DD` date under Done."""
    number = stage.split("_", 1)[0]
    for cells in table_rows(section(text, "Stages")):
        if cells and cells[0] == number:
            try:
                date.fromisoformat(cells[-1])
            except ValueError:
                return False
            return True
    return False


def read_run(run: Path) -> str | None:
    """A run's `RUN.md` with its `<!-- -->` comments taken out, or None when it has none."""
    run_md = run / "RUN.md"
    if not run_md.is_file():
        return None
    return COMMENT_RE.sub("", run_md.read_text(encoding="utf-8"))


@dataclass(frozen=True)
class Project:
    """The settings a project's `CLAUDE.md` declares for the feature flow."""

    root: Path
    workspace: Path
    rules: Path | None
    hooks: frozenset[str]
    formatter: str | None
    linter: str | None


def _declared(block: str, label: str) -> str | None:
    """The text after `- **<label>:**` in a block, or None when the line is absent."""
    found = re.search(rf"^- \*\*{re.escape(label)}:\*\*[ \t]*(.*)$", block, re.M)
    return found.group(1).strip() if found else None


def _command(line: str | None) -> str | None:
    """The command in backticks on a *Verifying your work* line; None when it is absent or unfilled."""
    if not line:
        return None
    found = BACKTICK_RE.search(line)
    if not found or found.group(1).startswith("[") or found.group(1).strip().lower() == "none":
        return None
    return found.group(1).strip()


def read_project(root: Path) -> Project | None:
    """The project's feature-flow settings, or None when its `CLAUDE.md` has no `## Feature Flow`."""
    claude_md = root / "CLAUDE.md"
    if not claude_md.is_file():
        return None
    text = COMMENT_RE.sub("", claude_md.read_text(encoding="utf-8"))
    if not re.search(r"^## Feature Flow\s*$", text, re.M):
        return None
    block = section(text, "Feature Flow")
    workspace_line = _declared(block, "Workspace") or ""
    found = BACKTICK_RE.search(workspace_line)
    workspace = root / (found.group(1) if found else "feature-run")
    rules_line = _declared(block, "Project rules") or ""
    found = BACKTICK_RE.search(rules_line)
    rules = root / found.group(1) if found else None
    named = re.split(r"[,\s]+", (_declared(block, "Hooks") or "").replace("`", ""))
    verifying = section(text, "Verifying your work")
    return Project(
        root=root,
        workspace=workspace,
        rules=rules,
        hooks=frozenset(name for name in named if name in HOOKS),
        formatter=_command(_declared(verifying, "Formatter")),
        linter=_command(_declared(verifying, "Linter")),
    )


def relative(project: Project, path: str | Path) -> str | None:
    """The path from the project root, with forward slashes; None when it is outside the project."""
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = project.root / candidate
    try:
        return candidate.resolve().relative_to(project.root.resolve()).as_posix()
    except (ValueError, OSError):
        return None


def rules_patterns(project: Project, heading: str) -> list[str]:
    """Each pattern in backticks under one `## ` heading of the project's `FLOW-RULES.md`."""
    if project.rules is None or not project.rules.is_file():
        return []
    text = COMMENT_RE.sub("", project.rules.read_text(encoding="utf-8"))
    return BACKTICK_RE.findall(section(text, heading))


@dataclass(frozen=True)
class Runbook:
    """A runbook the release manager approved in advance, from `FLOW-RULES.md` `## Runbooks`."""

    name: str
    command: str
    approved_by: str
    approved_on: str


RUNBOOK_RE = re.compile(r"^- `(?P<name>[^`]+)`:\s*`(?P<command>[^`]+)`\s*[—-]+\s*approved by\s+"
                        r"(?P<who>[^,]+?),\s*release manager,\s*(?P<when>\d{4}-\d{2}-\d{2})\s*$")


def read_runbooks(project: Project) -> tuple[list[Runbook], list[str]]:
    """The runbooks under `## Runbooks` in the project's `FLOW-RULES.md`, and a problem line for each
    entry that is not in the shape `- `name`: `command` — approved by <who>, release manager,
    YYYY-MM-DD`. An entry with a problem is not a runbook: nothing is approved by a line that does
    not say who approved it and when."""
    if project.rules is None or not project.rules.is_file():
        return [], []
    text = COMMENT_RE.sub("", project.rules.read_text(encoding="utf-8"))
    found: list[Runbook] = []
    problems: list[str] = []
    for line in section(text, "Runbooks").splitlines():
        if not line.strip().startswith("- "):
            continue
        match = RUNBOOK_RE.match(line.strip())
        if match is None:
            problems.append(f"not in the shape `name`: `command` — approved by <who>, release "
                            f"manager, YYYY-MM-DD: {line.strip()}")
            continue
        try:
            date.fromisoformat(match["when"])
        except ValueError:
            problems.append(f"date '{match['when']}' is not a real date: {line.strip()}")
            continue
        found.append(Runbook(match["name"].strip(), match["command"].strip(), match["who"].strip(),
                             match["when"]))
    return found, problems


def protected_patterns(project: Project) -> list[str]:
    """Each pattern in backticks under `## Protected paths` in the project's `FLOW-RULES.md`."""
    return rules_patterns(project, "Protected paths")


@dataclass(frozen=True)
class Build:
    """A run whose `plan.md` exists and whose Deploy is not done: its change is still being made."""

    name: str
    plan: Path
    files: tuple[str, ...]
    tests: tuple[str, ...]


def _paths(cells: list[str]) -> list[str]:
    """Each path in backticks in the cells, or a cell's whole text when it has none.

    A test named as `test/x.py::test_name` is the file `test/x.py`.
    """
    found: list[str] = []
    for cell in cells:
        names = BACKTICK_RE.findall(cell) or [cell]
        found += [name.split("::", 1)[0].strip().removeprefix("./") for name in names]
    return [name for name in found if name and not name.startswith("[")]


def building_runs(project: Project) -> list[Build]:
    """Each run being built, with the files its plan lists and the tests its *Proof* table names.

    *Files that change* lists files in its second column, *Proof* names each test in its third,
    as `templates/stage-files/plan.md` lays them out. A run stays here until its Deploy row has a
    Done date, so a round sent back from Test is still covered.
    """
    runs = project.workspace / "runs"
    if not runs.is_dir():
        return []
    found: list[Build] = []
    for run in sorted(path for path in runs.iterdir() if path.is_dir()):
        plan = run / "03_build" / "plan.md"
        text = read_run(run)
        if text is None or not plan.is_file() or stage_done(text, "05_deploy"):
            continue
        plan_text = COMMENT_RE.sub("", plan.read_text(encoding="utf-8"))
        files = _paths([cells[1] for cells in table_rows(section(plan_text, "Files that change"))
                        if len(cells) > 1])
        tests = _paths([cells[2] for cells in table_rows(section(plan_text, "Proof"))
                        if len(cells) > 2])
        found.append(Build(run.name, plan, tuple(files), tuple(tests)))
    return found


def matches(rel: str, pattern: str) -> bool:
    """True when a project-relative path matches a protected-path pattern.

    `*` matches any run of characters, `/` included, so `migrations/*` covers every file below
    `migrations/`. A pattern ending in `/` names a folder and everything in it.
    """
    pattern = pattern.strip().removeprefix("./")
    if pattern.endswith("/"):
        pattern += "*"
    return fnmatch.fnmatchcase(rel, pattern)
