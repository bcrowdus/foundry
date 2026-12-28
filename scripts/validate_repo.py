#!/usr/bin/env python3
"""Structural checks for the Foundry plugin repository.

Deterministic, dependency-light checks that `claude plugin validate` does not make, plus the
ones it does make that we do not want to depend on a CLI (and an auth session) to catch. Every
failure here is a defect that has actually shipped at least once.

Run:  python3 scripts/validate_repo.py
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARKETPLACE_JSON = ROOT / ".claude-plugin" / "marketplace.json"
MANIFEST_JSON = ROOT / ".claude-plugin" / "manifest.json"

# Foundry ships as four plugins out of one repository. Each installs as an isolated copy of its
# own directory, so every path below is relative to a *plugin* root, never the repository root.
PLUGINS_DIR = ROOT / "plugins"
PLUGIN_NAMES = (
    "foundry-brain", "foundry-python", "foundry-productivity", "foundry-flow",
)
PYTHON = PLUGINS_DIR / "foundry-python"
BRAIN = PLUGINS_DIR / "foundry-brain"

# Shared documents. A repository-root file is unreachable from inside an installed plugin, so each
# plugin that needs one carries a byte-identical copy at its own root; `shared/` is the source of
# truth. One row per file: its name in `shared/`, then the plugins that carry it. Later files go to
# some plugins and not others, which is why this is a table and not a single constant.
SHARED_DIR = ROOT / "shared"
SHARED_COPIES: dict[str, tuple[str, ...]] = {
    "PRECEDENCE.md": PLUGIN_NAMES,
    "tools/glossary_terms.py": ("foundry-productivity", "foundry-flow"),
    "procedures/in-laymans-terms.md": ("foundry-productivity", "foundry-flow"),
}

# An installed plugin is a copy of its own folder, so each one carries the repository's license.
LICENSE = ROOT / "LICENSE"

# Plugins whose skills and agents have moved their steps into `procedures/`. In one of these, an
# adapter file (a SKILL.md or an agent file) holds frontmatter and a single pointer line and nothing
# else. A plugin joins this list in the change that converts it, never before.
CONVERTED_PLUGINS: tuple[str, ...] = (
    "foundry-productivity", "foundry-brain", "foundry-python", "foundry-flow",
)

# marketplace.json accepts these at the top level; anything else is ignored at load time and
# is reported as a warning by `claude plugin validate --strict`.
MARKETPLACE_TOP_LEVEL = {
    "name", "description", "version", "owner", "plugins", "metadata", "$schema",
}


def plugin_json(name: str) -> Path:
    return PLUGINS_DIR / name / ".claude-plugin" / "plugin.json"



errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def load_json(path: Path) -> dict | None:
    try:
        content = json.loads(path.read_text("utf-8"))
        if isinstance(content, dict):
            return content
        fail(f"{path.relative_to(ROOT)}: not a JSON object")
    except FileNotFoundError:
        fail(f"{path.relative_to(ROOT)}: missing")
    except OSError as exc:
        fail(f"{path.relative_to(ROOT)}: cannot be read — {exc.strerror}")
    except ValueError as exc:  # not JSON, not UTF-8, or a number too long for Python to read
        fail(f"{path.relative_to(ROOT)}: invalid JSON — {exc}")
    return None


def check_manifests() -> None:
    marketplace = load_json(MARKETPLACE_JSON)
    load_json(MANIFEST_JSON)  # registry only; parse is the whole check
    if marketplace is None:
        return

    unknown = set(marketplace) - MARKETPLACE_TOP_LEVEL
    if unknown:
        fail(
            "marketplace.json: unknown top-level field(s) "
            f"{sorted(unknown)} — ignored at load, and --strict treats them as errors"
        )

    # Every plugin in the marketplace points at a directory in this repository, and every directory
    # in plugins/ is published. A plugin present on disk but unlisted ships to nobody.
    listed: dict[str, str] = {}
    for entry in marketplace.get("plugins", []):
        name, source = entry.get("name"), entry.get("source")
        if not name or not isinstance(source, str):
            fail(f"marketplace.json: plugin entry {entry!r} needs a 'name' and a string 'source'")
            continue
        listed[name] = source
        if not (ROOT / source).is_dir():
            fail(f"marketplace.json: plugin '{name}' source '{source}' is not a directory")
    for missing in sorted(set(PLUGIN_NAMES) - set(listed)):
        fail(f"marketplace.json: does not list plugin '{missing}', which exists in plugins/")
    for extra in sorted(set(listed) - set(PLUGIN_NAMES)):
        fail(f"marketplace.json: lists plugin '{extra}', which is not in PLUGIN_NAMES")

    for name in PLUGIN_NAMES:
        path = plugin_json(name)
        plugin = load_json(path)
        if plugin is None:
            continue
        rel = path.relative_to(ROOT)
        for field in ("name", "version", "description"):
            if not plugin.get(field):
                fail(f"{rel}: required field '{field}' is missing or empty")
        # The plugin's declared name IS its skill-invocation prefix. A mismatch against the
        # directory silently renames every command the plugin owns.
        if plugin.get("name") != name:
            fail(f"{rel}: name '{plugin.get('name')}' != directory '{name}' — the name is the "
                 "slash-command prefix, so this would rename every skill in the plugin")

        # `skills` takes directories; `agents` takes files. Shipping a directory in `agents` fails
        # `claude plugin validate --strict` outright — it did, in v1.0.0. Paths are relative to the
        # plugin, not the repository.
        base = PLUGINS_DIR / name
        for entry in plugin.get("skills", []):
            if not (base / entry).is_dir():
                fail(f"{rel} skills: '{entry}' is not a directory that exists")
        for entry in plugin.get("agents", []):
            target = base / entry
            if entry.endswith("/") or target.is_dir():
                fail(f"{rel} agents: '{entry}' is a directory; this field takes file paths")
            elif not target.is_file():
                fail(f"{rel} agents: '{entry}' does not exist")


def frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text()
    if not text.startswith("---\n"):
        return {}
    block = text.split("---\n", 2)[1]
    out: dict[str, str] = {}
    for line in block.splitlines():
        match = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if match:
            out[match.group(1)] = match.group(2).strip()
    return out


def skill_files(plugin_name: str) -> list[Path]:
    """Every SKILL.md a plugin declares, resolved against the plugin root."""
    plugin = load_json(plugin_json(plugin_name)) or {}
    base = PLUGINS_DIR / plugin_name
    found: list[Path] = []
    for entry in plugin.get("skills", []):
        directory = base / entry
        if directory.is_dir():
            found.extend(sorted(directory.glob("*/SKILL.md")))
    return found


def check_skills() -> None:
    """Skill names must be unique *within* a plugin. Across plugins the prefix disambiguates them.

    Two plugins may both ship a skill called `code-review` — the installed marketplace does exactly
    that — so uniqueness is checked per plugin rather than repository-wide.
    """
    for plugin_name in PLUGIN_NAMES:
        seen: dict[str, Path] = {}
        for skill_md in skill_files(plugin_name):
            meta = frontmatter(skill_md)
            rel = skill_md.relative_to(ROOT)
            if not meta.get("name"):
                fail(f"{rel}: frontmatter has no 'name'")
            if not meta.get("description"):
                fail(f"{rel}: frontmatter has no 'description'")
            name = meta.get("name")
            if name and name != skill_md.parent.name:
                fail(f"{rel}: frontmatter name '{name}' != directory '{skill_md.parent.name}'")
            if name and name in seen:
                fail(f"duplicate skill name '{name}' in {plugin_name}: {rel} and {seen[name]}")
            elif name:
                seen[name] = rel


# Prose that counts the skills goes stale the moment one is added — the README and Getting Started
# both claimed 22 for the three releases after the 23rd shipped. Spelled-out forms are checked too,
# because that is how the README writes it.
NUMBER_WORDS = {
    "twenty-two": 22, "twenty-three": 23, "twenty-four": 24, "twenty-five": 25,
    "twenty-six": 26,
    "twenty-seven": 27, "twenty-eight": 28, "twenty-nine": 29, "thirty": 30,
}
SKILL_COUNT_RE = re.compile(r"\b(\d+|twenty-\w+|thirty)\s+skills\b", re.IGNORECASE)
COUNTING_DOCS = ("README.md", "docs/getting-started.md")


def check_skill_counts() -> None:
    """Every prose skill count matches reality, and the manifest registry lists every skill.

    A count is checked against the plugin that owns the document. A repository-level document
    counts all three; a plugin's own README counts only its own, because that is the number a user
    who installed just that plugin sees.
    """
    manifest = load_json(MANIFEST_JSON) or {}
    per_plugin = {name: {p.parent.name for p in skill_files(name)} for name in PLUGIN_NAMES}
    total = sum(len(names) for names in per_plugin.values())

    for entry in manifest.get("registry", []):
        name = entry.get("plugin")
        declared = set(entry.get("skills", []))
        actual = per_plugin.get(name)
        if actual is None:
            fail(f"manifest.json: registry entry '{name}' is not a known plugin")
            continue
        for missing in sorted(actual - declared):
            fail(f"manifest.json: plugin '{name}' does not list skill '{missing}'")
        for extra in sorted(declared - actual):
            fail(f"manifest.json: plugin '{name}' lists '{extra}', which has no SKILL.md")

    counted: list[tuple[str, int]] = [(rel, total) for rel in COUNTING_DOCS]
    counted += [(f"plugins/{name}/README.md", len(per_plugin[name])) for name in PLUGIN_NAMES]
    for rel, expected in counted:
        path = ROOT / rel
        if not path.is_file():
            continue
        for raw in SKILL_COUNT_RE.findall(_before_history(path.read_text())):
            claimed = int(raw) if raw.isdigit() else NUMBER_WORDS.get(raw.lower())
            if claimed is not None and claimed != expected:
                fail(f"{rel}: claims {raw} skills; {expected} is the number it should state")


LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "#", "${")

# A template is copied into a consuming project, so its links resolve against where it *lands*,
# not against this repository. Checking them here needs that destination declared. The L3 template
# linked `../docs/architecture/` while landing in `rubrics/L3/`, one level short, and survived
# because templates/ was skipped wholesale.
TEMPLATE_DESTINATIONS = {
    "plugins/foundry-python/templates/L3-feature-rubric.md": "rubrics/L3",
    "plugins/foundry-python/templates/L2-integration-rubric.md": "rubrics",
}

# Files another runtime consumes, or that get copied into a project. `${CLAUDE_PLUGIN_ROOT}` is a
# Claude Code construct expanded only by the skill loader: written as a path in one of these it is
# dead text at best, and unusable outside Claude Code at worst. See AGENTS.md, "adapter layer".
PORTABLE_DIRS = (
    "plugins/foundry-python/guides",
    "plugins/foundry-python/rubrics",
    "plugins/foundry-python/templates",
    "plugins/foundry-brain/templates",
    "plugins/foundry-brain/migrations",
    "plugins/foundry-brain/prompts",
    "plugins/foundry-productivity/templates",
    "plugins/foundry-flow/templates",
)

# The rulesets are portable too — another runtime consuming Foundry reads the precedence chain and
# each plugin's rules. They are files rather than a directory, and they carry one exemption.
# Each shared document is listed at its source only; the per-plugin copies are asserted
# byte-identical to it, so checking the source checks every copy.
PORTABLE_FILES = (
    "shared/PRECEDENCE.md",
    "plugins/foundry-brain/RULES.md",
    "plugins/foundry-python/RULES.md",
    "plugins/foundry-productivity/RULES.md",
    "plugins/foundry-flow/RULES.md",
)

# A change log records what was true, including a defect specific to one runtime. Rewriting history
# to satisfy a rule about the present destroys the reason anyone believed the old thing.
HISTORY_HEADINGS = ("## Change log", "## Changelog", "## 6. What Foundry changed")


def check_template_links() -> None:
    """A template's links must resolve from where the template *lands*, not from where it lives.

    Only depth is checkable here — the consuming project does not exist yet — so this asserts that
    a link climbing out of the destination stays inside the project rather than escaping above it.
    """
    for rel, destination in TEMPLATE_DESTINATIONS.items():
        template = ROOT / rel
        if not template.is_file():
            fail(f"{rel}: declared in TEMPLATE_DESTINATIONS but does not exist")
            continue
        depth = len(Path(destination).parts)
        for target in LINK_RE.findall(template.read_text()):
            target = target.strip()
            if target.startswith(SKIP_PREFIXES) or not target:
                continue
            climbs = len([p for p in Path(target.split("#", 1)[0]).parts if p == ".."])
            if climbs > depth:
                fail(
                    f"{rel}: link '{target}' climbs {climbs} level(s) from '{destination}/', "
                    f"which is only {depth} deep — it escapes the consuming project"
                )


def _before_history(text: str) -> str:
    """Everything up to the change log. History is quoted, not instructed."""
    cuts = [text.index(heading) for heading in HISTORY_HEADINGS if heading in text]
    return text[: min(cuts)] if cuts else text


def check_portability() -> None:
    """`${CLAUDE_PLUGIN_ROOT}/<path>` must not appear in a file another runtime consumes.

    A bare mention in prose is fine anywhere — explaining the Claude binding is exactly what a
    portable document should do. It is the *path* that does not survive leaving Claude Code.
    """
    portable: list[Path] = []
    for directory in PORTABLE_DIRS:
        base = ROOT / directory
        if not base.is_dir():
            fail(f"{directory}: declared portable but does not exist")
            continue
        portable.extend(sorted(base.rglob("*.md")))
    for name in PORTABLE_FILES:
        path = ROOT / name
        if not path.is_file():
            fail(f"{name}: declared portable but does not exist")
        else:
            portable.append(path)
    # Every plugin's procedures and their index are portable. They arrive plugin by plugin, so
    # their absence is not a failure; the adapter check fails a converted plugin that lacks them.
    for plugin_name in PLUGIN_NAMES:
        base = PLUGINS_DIR / plugin_name
        portable.extend(sorted((base / "procedures").rglob("*.md")))
        if (base / "PROCEDURES.md").is_file():
            portable.append(base / "PROCEDURES.md")

    for md in portable:
        for target in set(PLUGIN_ROOT_RE.findall(_before_history(md.read_text()))):
            fail(
                f"{md.relative_to(ROOT)}: ${{CLAUDE_PLUGIN_ROOT}}/{target} in a portable file "
                "— use a repository-relative link (AGENTS.md, adapter layer)"
            )


# A skill that stages broadly commits whatever else was dirty in the worktree — a human's
# work-in-progress included. brain/RULES.md rule 29 forbids it; these are the
# spellings that would slip past a prose rule.
# Matched as whole arguments: `git add .standards/python` stages one explicit path and is fine,
# while `git add .` stages the worktree. Substring matching cannot tell them apart.
BROAD_STAGE_RE = re.compile(r"git\s+(?:add\s+(?:-A\b|--all\b|\.(?=[\s`'\"]|$))|commit\s+-a[m]?\b)")
# Anything that instructs a commit must carry the inspect-then-stage-by-path invariant, not merely
# avoid the broad form — silence about staging is how the broad form gets chosen by default. This
# is DISCOVERED rather than enumerated: a hand-maintained list of three skills missed three more
# commit-capable paths (brain-dump, consult-brain, the digest prompt) for a whole release.
# Chasing phrasings with a regex is a losing game — "if the user asks to commit, use…" and
# "finish with a commit" read nothing alike. The rule instead: a document that mentions committing
# at all must either carry the staging invariant or say plainly that it does not commit. Both are
# cheap to write, and the second is already true of most skills.
# Distinguishing "commit" the verb from "commit" the noun by regex is a losing game — "one commit
# from being published" and "do not edit, archive, delete, or commit anything" both match anything
# loose enough to catch "if the user asks to commit, use…". So the rule fails CLOSED instead: every
# agent-facing file that mentions committing must either carry the staging invariant or appear
# below with a reason. A hand-maintained list of committers failed open and missed three paths for
# a release; a list of exemptions cannot, because a new file is caught until someone accounts for it.
COMMIT_MENTION_RE = re.compile(r"\bcommit(?:s|ting)?\b", re.I)
STAGE_INVARIANT = ("git status", "explicit path")
COMMIT_SEARCH_DIRS = tuple(f"plugins/{name}" for name in PLUGIN_NAMES)
# An unqualified refusal exempts a file on its own — most read-only skills already say it.
DISCLAIMS_COMMIT = ("do not commit", "does not commit", "never commit", "do not `git init`, and do not commit")
# ...but a refusal with an exception is not a refusal. "Do not commit unless asked" describes a
# skill that commits, and that phrasing is exactly how brain-dump and consult-brain went unnoticed.
DISCLAIMER_EXCEPTIONS = ("unless asked", "if asked", "asks to commit", "asks you to commit")
# Files reviewed and confirmed not to commit, where the wording does not match either pattern.
COMMIT_EXEMPT = {
    "plugins/foundry-brain/procedures/review-brain.md": "read-only; states it never commits",
    "plugins/foundry-brain/procedures/validate-brain.md": "read-only preflight; states it never commits",
    "plugins/foundry-brain/skills/validate-brain/SKILL.md": "a pointer; 'commit' is in its description, 'before review or commit'",
    "plugins/foundry-brain/procedures/query-brain.md": "read-only; mentions the archive, does not write",
    "plugins/foundry-python/procedures/python-auditor.md": "states 'Never commit, push, or open a pull request'",
}


def repository_markdown() -> list[Path]:
    """Every Markdown file of this checkout. A worktree under `.claude/worktrees/` is another one."""
    return [
        md for md in sorted(ROOT.rglob("*.md"))
        if ".git" not in md.parts
        and md.relative_to(ROOT).parts[:2] != (".claude", "worktrees")
    ]


def check_commit_scope() -> None:
    """No skill stages broadly, and every skill that commits says how it stages."""
    for md in repository_markdown():
        lines = md.read_text().splitlines()
        for number, line in enumerate(lines):
            for match in BROAD_STAGE_RE.finditer(line):
                phrase = match.group(0)
                # A prohibition quotes the phrase in order to forbid it, which is the opposite of
                # instructing it. Look only at the sentence around it, not the whole document — a
                # stray "never" three sections away is not a prohibition of this line.
                window = " ".join(lines[max(0, number - 1):number + 2]).lower()
                if not any(word in window for word in ("never", "not ", "forbid", "instead of")):
                    fail(
                        f"{md.relative_to(ROOT)}:{number + 1}: instructs '{phrase}' — stage by "
                        "explicit path (brain/RULES.md rule 29)"
                    )

    agent_facing: list[Path] = []
    for directory in COMMIT_SEARCH_DIRS:
        base = ROOT / directory
        if not base.is_dir():
            continue
        agent_facing.extend(sorted(base.glob("skills/*/SKILL.md")))
        agent_facing.extend(sorted((base / "prompts").glob("*.md")))
        # A converted plugin's steps live in its procedures, so its commit instructions do too.
        agent_facing.extend(sorted((base / "procedures").glob("*.md")))
        agent_facing.extend(sorted((base / "agents").glob("*.md")))

    for md in agent_facing:
            text = flat(md.read_text())
            if not COMMIT_MENTION_RE.search(text):
                continue
            if str(md.relative_to(ROOT)) in COMMIT_EXEMPT:
                continue
            lowered = text.lower()
            if any(p in lowered for p in DISCLAIMS_COMMIT) and not any(
                p in lowered for p in DISCLAIMER_EXCEPTIONS
            ):
                continue
            missing = [token for token in STAGE_INVARIANT if token not in text]
            if missing:
                fail(
                    f"{md.relative_to(ROOT)}: mentions committing without the staging invariant "
                    f"(missing {missing}) — carry brain/RULES.md rule 29, or say plainly that "
                    "this skill does not commit"
                )


# `${CLAUDE_PLUGIN_ROOT}` is an environment variable only inside the skill loader. In a Bash
# session it is empty — measured: `echo "[${CLAUDE_PLUGIN_ROOT}]"` prints `[]` — so a command
# built with it runs against a path starting `/` and fails. Skill text may name the variable freely; a
# shell command inside a skill may not.
SHELL_FENCE_RE = re.compile(r"```(?:bash|sh|shell|console|zsh)\n(.*?)```", re.S)


def check_shell_commands() -> None:
    """No skill puts ${CLAUDE_PLUGIN_ROOT} inside a shell command."""
    for plugin_name in PLUGIN_NAMES:
        for skill_md in skill_files(plugin_name):
            for fence in SHELL_FENCE_RE.findall(skill_md.read_text()):
                if "CLAUDE_PLUGIN_ROOT" in fence:
                    fail(
                        f"{skill_md.relative_to(ROOT)}: a shell command uses "
                        "${CLAUDE_PLUGIN_ROOT}, which is empty outside the skill loader — "
                        "write the resolved path into the command instead"
                    )


# A `verify: gate` item is decided by reading tool output. When such an item's text grows past what
# the tool observes, the audit reports Pass for an obligation nothing examined — measured three
# times (L0-08 twice, L1-19 once). Every gate item must appear in the mapping table in
# rubrics/README.md, which forces the question "which command decides this?" at edit time.
RUBRIC_FILES = (
    "plugins/foundry-python/rubrics/L0-universal.md",
    "plugins/foundry-python/rubrics/L1-python-fastapi.md",
)
RUBRIC_README = PYTHON / "rubrics" / "README.md"
ITEM_ROW_RE = re.compile(r"^\|\s*(L[01]-\d{2})\s*\|[^|]*\|[^|]*\|\s*(gate|test|review)\s*\|", re.M)
COVERAGE_HEADING = "## Which command decides each `verify: gate` item"


def check_gate_coverage() -> None:
    """Every `verify: gate` item names the command that decides it, and vice versa."""
    gate_items: set[str] = set()
    for name in RUBRIC_FILES:
        path = ROOT / name
        if not path.is_file():
            fail(f"{name}: missing")
            continue
        rows = ITEM_ROW_RE.findall(path.read_text())
        if not rows:
            fail(f"{name}: no rubric item rows parsed — has the item table changed shape?")
        gate_items.update(item for item, mode in rows if mode == "gate")

    if not RUBRIC_README.is_file():
        fail(f"{RUBRIC_README.relative_to(ROOT)}: missing")
        return
    text = RUBRIC_README.read_text()
    if COVERAGE_HEADING not in text:
        fail(f"{RUBRIC_README.relative_to(ROOT)}: no '{COVERAGE_HEADING}' section")
        return
    section = text[text.index(COVERAGE_HEADING):]
    section = section[: section.index("\n---")] if "\n---" in section else section
    mapped = set(re.findall(r"^\|\s*(L[01]-\d{2})\s*\|", section, re.M))

    for item in sorted(gate_items - mapped):
        fail(
            f"{RUBRIC_README.relative_to(ROOT)}: {item} is `verify: gate` but names no deciding command "
            "— add a row saying which command settles it and what that command observes"
        )
    for item in sorted(mapped - gate_items):
        fail(
            f"{RUBRIC_README.relative_to(ROOT)}: the gate-coverage table lists {item}, which is no longer "
            "`verify: gate` — remove the row"
        )


def check_relative_links() -> None:
    """Relative links must resolve — except inside templates/, which check_template_links owns.

    A template's links describe paths in the *consuming* project (`../archive/<date>-topic.md`),
    not paths in this repository, so resolving them here would be meaningless.
    """
    for md in repository_markdown():
        if "templates" in md.parts:
            continue
        for target in LINK_RE.findall(md.read_text()):
            target = target.strip()
            if target.startswith(SKIP_PREFIXES) or not target:
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                fail(f"{md.relative_to(ROOT)}: broken relative link → {target}")


BRAIN_RULES = BRAIN / "RULES.md"

# The digest and the archive move are described in two places each — a procedure and a prompt. Both
# have to carry the invariant, because either one alone is a convention only one side implements.
DIGEST_SURFACES = (BRAIN / "prompts" / "digest.md", BRAIN / "procedures" / "digest-brain.md")

# Every procedure that writes a dated capture into raw/. A name allocated against raw/ alone can
# collide with an already-archived capture, and the next archive move would overwrite it.
RAW_WRITERS = tuple(
    BRAIN / "procedures" / f"{name}.md"
    for name in ("brain-dump", "interview-brain", "consult-brain", "absorb-projects")
)

# Procedures that copy a file in under its own name. That path is more dangerous than a dated
# capture: the file it would overwrite may not have been digested, so nothing has read it.
ATTACHMENT_WRITERS = tuple(
    BRAIN / "procedures" / f"{name}.md" for name in ("brain-dump", "interview-brain")
)

# Standardized sentinel phrases. They are deliberately fixed wording so they can be checked;
# rephrasing one is a decision to remove the check with it.
NO_PROPOSAL_READ = "Never read `<brain-root>/proposals/`"
NO_OVERWRITE = "add `-2`, `-3` until"
DUAL_NAMESPACE = "against both `<brain-root>/raw/` and `<brain-root>/archive/`"
# The attachment path needs its own sentinel — a skill with two write paths used to pass on the
# strength of one, which is how the copied-file collision survived the first round of fixes.
ATTACHMENT_ALLOC = "before the extension until it is free"
# A file the digest cannot read must not be archived as though it had been curated.
UNREAD_NOT_ARCHIVED = ("could not be read", "curated")
# Rule 30: a capture's links are normalized BEFORE the move, because rule 1 bars editing it after.
# Both digest surfaces carry it, or one side implements a convention the other does not.
LINKS_BEFORE_MOVE = "rule 30"

RULE_HEADING_RE = re.compile(r"^(\d+)\. \*\*", re.MULTILINE)
RULE_CITE_RE = re.compile(r"rule (\d+)")
PLUGIN_ROOT_RE = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_.-]+/?)")

# Rule numbers held open but not yet written. Citing one would fix a meaning it does not have.
# Empty since 2026-08-24: rule 23 was the last reservation and page kinds spent it on per-kind
# derived indexes. The check stays — the next reservation gets guarded without rebuilding it.
RESERVED_RULES: set[int] = set()


def flat(text: str) -> str:
    """Collapse whitespace so a sentinel phrase survives being re-wrapped across lines."""
    return " ".join(text.split())


def check_brain_invariants() -> None:
    """Filesystem and quarantine invariants that a prose ruleset cannot enforce on its own.

    Each check corresponds to a defect found by review on 2026-08-22 — a proposal laundered into
    the wiki, a capture overwritten in the archive, a read-only skill that wrote.
    """
    if not BRAIN_RULES.exists():
        fail(f"{BRAIN_RULES.relative_to(ROOT)}: missing")
        return
    rules_text = BRAIN_RULES.read_text()

    # 1. The digest must never read the quarantine, on both surfaces.
    for path in DIGEST_SURFACES:
        if NO_PROPOSAL_READ not in flat(path.read_text()):
            fail(f"{path.relative_to(ROOT)}: missing the proposals prohibition ({NO_PROPOSAL_READ!r})")

    # 2. The archive move must refuse to overwrite, on both surfaces.
    for path in DIGEST_SURFACES:
        if NO_OVERWRITE not in flat(path.read_text()):
            fail(f"{path.relative_to(ROOT)}: archive move does not refuse to overwrite")

    # 3. Every raw writer allocates names against raw/ AND archive/.
    for path in RAW_WRITERS:
        if not path.exists():
            fail(f"{path.relative_to(ROOT)}: missing")
        elif DUAL_NAMESPACE not in flat(path.read_text()):
            fail(f"{path.relative_to(ROOT)}: allocates capture names without checking archive/")

    # 3b. Skills that copy a file in under its own name carry their own collision rule.
    for path in ATTACHMENT_WRITERS:
        if ATTACHMENT_ALLOC not in flat(path.read_text()):
            fail(f"{path.relative_to(ROOT)}: copies files in without a filename collision rule")

    # 3c. The digest archives only what it curated; unreadable files stay in raw/ and get reported.
    for path in DIGEST_SURFACES:
        text = flat(path.read_text())
        if not all(token in text for token in UNREAD_NOT_ARCHIVED):
            fail(f"{path.relative_to(ROOT)}: does not distinguish a curated file from an unread one")

    # 3d. Links are normalized before the archive move — after it, rule 1 forbids the repair.
    for path in DIGEST_SURFACES:
        if LINKS_BEFORE_MOVE not in flat(path.read_text()):
            fail(
                f"{path.relative_to(ROOT)}: does not normalize capture links before archiving "
                "(rule 30) — a root-relative link breaks on the move and cannot be repaired after"
            )

    # 4. query-brain is read-only. It may name a proposal; it may never write one.
    query = BRAIN / "procedures" / "query-brain.md"
    query_text = query.read_text()
    if "Read-only." not in flat(query_text):
        fail(f"{query.relative_to(ROOT)}: no longer states its read-only contract")
    if "write it to `<brain-root>/proposals/`" in flat(query_text):
        fail(f"{query.relative_to(ROOT)}: instructs a write, contradicting its read-only contract")

    # 5. Every cited rule number exists, and the reserved ones stay uncited.
    defined = {int(n) for n in RULE_HEADING_RE.findall(rules_text)}
    for md in sorted(BRAIN.rglob("*.md")):
        for cite in {int(n) for n in RULE_CITE_RE.findall(md.read_text())}:
            if cite in RESERVED_RULES:
                fail(f"{md.relative_to(ROOT)}: cites rule {cite}, which is reserved and undefined")
            elif cite not in defined:
                fail(f"{md.relative_to(ROOT)}: cites rule {cite}, which does not exist in {BRAIN_RULES.relative_to(ROOT)}")


def check_plugin_isolation() -> None:
    """No plugin reaches outside itself, and what two plugins share is provably identical.

    A cross-plugin path is the failure mode this split introduces, and it fails silently: the path
    resolves to nothing and the skill carries on as though it had read the file.

    The test is existence, not a list of forbidden names. `${CLAUDE_PLUGIN_ROOT}/<x>` is correct
    exactly when `<x>` exists inside the plugin that wrote it — which catches a sibling's directory,
    a repository-root document, and a path left behind by a rename, without a list to maintain.

    Change-log sections are exempt: a history entry quotes a path in order to record that it was
    once wrong, and rewriting it would destroy the reason anyone believed the old thing.
    """
    for plugin_name in PLUGIN_NAMES:
        base = PLUGINS_DIR / plugin_name
        if not base.is_dir():
            fail(f"plugins/{plugin_name}: declared in PLUGIN_NAMES but does not exist")
            continue
        for md in sorted(base.rglob("*.md")):
            for target in set(PLUGIN_ROOT_RE.findall(_before_history(md.read_text()))):
                if not (base / target.rstrip("/")).exists():
                    fail(
                        f"{md.relative_to(ROOT)}: ${{CLAUDE_PLUGIN_ROOT}}/{target} does not exist "
                        f"in '{plugin_name}' — each plugin installs as an isolated copy of its own "
                        "directory, so this resolves to nothing, and does so silently"
                    )

    # A shipped file may not link above its own plugin either. Same failure, different syntax: the
    # link resolves in the repository and breaks for everyone who installed the plugin.
    for plugin_name in PLUGIN_NAMES:
        base = PLUGINS_DIR / plugin_name
        if not base.is_dir():
            continue
        for md in sorted(base.rglob("*.md")):
            if "templates" in md.relative_to(base).parts:
                continue  # a template's links resolve in the consuming project
            for target in LINK_RE.findall(_before_history(md.read_text())):
                target = target.strip()
                if target.startswith(SKIP_PREFIXES) or not target:
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (md.parent / path_part).resolve()
                if base.resolve() not in resolved.parents and resolved != base.resolve():
                    fail(
                        f"{md.relative_to(ROOT)}: link '{target}' climbs out of '{plugin_name}' — "
                        "it resolves in this repository and breaks in an installed plugin"
                    )

    # Shared documents: one source, a byte-identical copy in each plugin that carries it. A drifted
    # copy means two plugins working under different versions of the same text.
    for name, carriers in SHARED_COPIES.items():
        source = SHARED_DIR / name
        if not source.is_file():
            fail(f"shared/{name}: missing — it is the source of every plugin's copy")
            continue
        expected = source.read_bytes()
        for plugin_name in carriers:
            copy = PLUGINS_DIR / plugin_name / name
            if not copy.is_file():
                fail(f"{copy.relative_to(ROOT)}: missing — copy it from shared/{name}")
            elif copy.read_bytes() != expected:
                fail(
                    f"{copy.relative_to(ROOT)}: differs from shared/{name} — edit the source "
                    "and re-copy, never the copy"
                )


def check_licenses() -> None:
    """Every plugin carries a byte-identical copy of the root LICENSE."""
    if not LICENSE.is_file():
        fail("LICENSE: missing")
        return
    expected = LICENSE.read_bytes()
    for plugin_name in PLUGIN_NAMES:
        copy = PLUGINS_DIR / plugin_name / "LICENSE"
        if not copy.is_file() or copy.read_bytes() != expected:
            fail(f"{copy.relative_to(ROOT)}: missing or differs — copy it from LICENSE")


# The one line an adapter file may carry after its frontmatter. The variable is optional because a
# skill needs it to reach its own plugin from the project's working directory, and an agent may not.
POINTER_RE = re.compile(r"^Follow `(?:\$\{CLAUDE_PLUGIN_ROOT\}/)?procedures/([\w./-]+\.md)` exactly\.$")


def adapter_files(plugin_name: str) -> list[Path]:
    """Every SKILL.md and agent file a plugin declares."""
    plugin = load_json(plugin_json(plugin_name)) or {}
    base = PLUGINS_DIR / plugin_name
    agents = [base / entry for entry in plugin.get("agents", []) if (base / entry).is_file()]
    return skill_files(plugin_name) + agents


def check_adapters() -> None:
    """In a converted plugin, a skill or agent file is settings and a pointer, and nothing else.

    The steps live in `procedures/`, which any runtime can read. A step left in the adapter runs
    only under Claude Code, and drifts from the procedure the moment someone edits one and not the
    other. The pointer must also name a procedure that exists: a broken one leaves the skill with
    nothing to do, and nothing says so.
    """
    for plugin_name in CONVERTED_PLUGINS:
        base = PLUGINS_DIR / plugin_name
        if not (base / "PROCEDURES.md").is_file():
            fail(f"plugins/{plugin_name}/PROCEDURES.md: missing — a converted plugin lists its procedures")
        for adapter in adapter_files(plugin_name):
            rel = adapter.relative_to(ROOT)
            text = adapter.read_text()
            if not text.startswith("---\n") or text.count("---\n") < 2:
                fail(f"{rel}: no frontmatter — an adapter file is frontmatter and a pointer")
                continue
            body = [line for line in text.split("---\n", 2)[2].splitlines() if line.strip()]
            match = POINTER_RE.match(body[0].strip()) if len(body) == 1 else None
            if not match:
                fail(
                    f"{rel}: holds {len(body)} line(s) after its frontmatter — it must hold only "
                    "\"Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md` exactly.\" (the variable "
                    "may be left out) — AGENTS.md, procedures"
                )
            elif not (base / "procedures" / match.group(1)).is_file():
                fail(f"{rel}: points at procedures/{match.group(1)}, which does not exist")


# Locked rules are listed in one place in each ruleset: a `## Locked rules` section holding a table,
# one row per rule — `| # | Rule | Why it is locked |`. The Rule cell names the rule the way the
# ruleset writes it: its number (`14`), or its heading or bold title text (`Non-Negotiable Rules`).
# An extension file may add to a locked rule but never replace it; this table is how a check finds
# them. Decided by Brinn, 2026-11-15, over a marker written on each rule, because the three
# rulesets are laid out differently and one table needs one check where a marker needs three.
LOCKED_HEADING = "## Locked rules"
LOCKED_ROW_RE = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$")
TITLE_RE = re.compile(r"^(?:#+\s+(?:(\d+)\.\s+)?(.+?)|(\d+)\.\s+\*\*(.+?)\*\*.*)\s*$", re.M)


def check_locked_rules() -> None:
    """Each ruleset marks its locked rules in one agreed way, and each one it names exists.

    A locked rule nobody can find is not locked: the extension-file check would let a project
    replace it. So the section is optional, but if present it is the only one, it is a table, and
    every row names a rule this file defines.
    """
    for plugin_name in PLUGIN_NAMES:
        rules = PLUGINS_DIR / plugin_name / "RULES.md"
        if not rules.is_file():
            continue
        rel = rules.relative_to(ROOT)
        text = _before_history(rules.read_text())
        count = text.count(f"\n{LOCKED_HEADING}\n")
        if count == 0:
            continue
        if count > 1:
            fail(f"{rel}: '{LOCKED_HEADING}' appears {count} times — locked rules are listed in one place")
            continue
        section = text.split(f"\n{LOCKED_HEADING}\n", 1)[1].split("\n## ", 1)[0]
        table = [line for line in section.splitlines() if line.startswith("|")]
        rows = [LOCKED_ROW_RE.match(line) for line in table[2:]]
        if len(table) < 3:
            fail(f"{rel}: '{LOCKED_HEADING}' has no table — one row per rule: | # | Rule | Why it is locked |")
            continue
        numbers: set[str] = set()
        titles: set[str] = set()
        for match in TITLE_RE.finditer(text):
            heading_no, heading, rule_no, rule_title = match.groups()
            numbers.update(n for n in (heading_no, rule_no) if n)
            titles.update(s.strip().rstrip(".") for s in (heading, rule_title) if s)
        for line, row in zip(table[2:], rows):
            if not row:
                fail(f"{rel}: locked-rules row is not '| # | Rule | Why it is locked |': {line}")
                continue
            rule, why = row.group(2).strip("`"), row.group(3)
            if not why:
                fail(f"{rel}: locked rule '{rule}' gives no reason it is locked")
            found = rule in numbers if rule.isdigit() else rule.rstrip(".") in titles
            if not found:
                fail(f"{rel}: '{LOCKED_HEADING}' names '{rule}', which is not a rule in this file")


# Three whole numbers. `[0-9]` and not `\d`, which also matches the digits of other alphabets.
NUMBER = r"(0|[1-9][0-9]*)"
VERSION_RE = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}")
MAIN = "origin/main"


class GitError(Exception):
    """git could not answer. The message is the reason, and can always be printed."""


def git(*args: str, env: dict[str, str] | None = None) -> str:
    """What git prints for a command run in this repository; `env` replaces the environment."""
    env = {**(os.environ if env is None else env), "LC_ALL": "C"}  # messages in English, to read them
    try:
        # `surrogateescape` keeps a byte that is not UTF-8, so a path that has one still works.
        res = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, encoding="utf-8",
                             errors="surrogateescape", check=False, env=env)
    except (OSError, ValueError) as exc:  # git is not installed, or an argument has a zero byte in it
        raise GitError(str(exc)) from exc
    lines = res.stderr.strip().splitlines()
    # git goes on without a folder or a file that it cannot open, and its answer leaves that out. It
    # names a folder in a warning, and starts the line with the path for a file.
    closed = [line for line in lines if line.startswith(("warning: could not open directory", "plugins/"))]
    if res.returncode != 0 or closed:
        # Other warnings are not the reason.
        reasons = [line for line in lines if line.startswith(("error:", "fatal:"))] or closed or lines
        reason = "; ".join(reasons)
        # Python cannot print a kept byte, so it is shown as "?".
        raise GitError(reason.encode("utf-8", "replace").decode("utf-8") or "no message")
    return res.stdout


def version_numbers(version: object) -> tuple[tuple[int, str], ...] | None:
    """((1, "1"), (2, "10"), (1, "0")) for "1.10.0"; None for anything that is not a version.

    Python compares two of these from left to right. Each number is its count of digits and then the
    digits, which puts them in the right order because none has a leading zero. They stay text because
    Python does not turn more than 4,300 digits into a number.
    """
    match = VERSION_RE.fullmatch(version) if isinstance(version, str) else None
    return tuple((len(number), number) for number in match.groups()) if match else None


def version_at(commit: str, path: str) -> object:
    """The version in a `plugin.json` as `commit` has it; None where it has no readable one."""
    if not git("ls-tree", "--name-only", commit, "--", path):
        return None
    try:
        plugin = json.loads(git("show", f"{commit}:{path}"))
    except ValueError:  # as in `load_json`, but what is on `main` is not this branch's to fix
        return None
    return plugin.get("version") if isinstance(plugin, dict) else None


def plugin_files(name: str) -> set[str]:
    """The files a plugin has on disk, committed or not, without the ones git ignores."""
    listed = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", f"plugins/{name}")
    return {path for path in listed.split("\0") if path and os.path.lexists(ROOT / path)}


def changed_plugin_files(points: list[str]) -> set[str]:
    """The files in `plugins/` that differ from every one of `points`, staged or on disk.

    Git compares two pictures of the folder with each point: what is staged, and what a commit would
    hold if everything on disk were staged. The second is built in a copy of the index and a temporary
    object folder, so nothing is written in `.git` and what is staged stays as it is. It starts from
    what is staged because the index holds what the disk cannot show, such as an ignored file that is
    tracked.
    """
    changed: set[str] = set()
    objects = (ROOT / git("rev-parse", "--git-path", "objects").strip()).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        new_objects = Path(tmp) / "objects"
        # Where git also looks for objects. The variable for this splits a path that has a colon in it.
        # Written as bytes because Python would end the line with `\r\n` on Windows.
        (new_objects / "info").mkdir(parents=True)
        (new_objects / "info" / "alternates").write_bytes(os.fsencode(f"{objects.as_posix()}\n"))
        index = Path(tmp) / "index"
        # `copy2` keeps the time of the index. Git needs it to know which files it must read again.
        shutil.copy2(ROOT / git("rev-parse", "--git-path", "index").strip(), index)
        on_disk = {**os.environ, "GIT_INDEX_FILE": str(index),
                   "GIT_OBJECT_DIRECTORY": str(new_objects)}
        git("-c", "core.splitIndex=false", "add", "--all", "--", "plugins", env=on_disk)
        for env in (None, on_disk):  # None is the index as it is: what is staged
            differs = [git("diff", "--cached", "--name-only", "--no-renames", "--ignore-submodules=none",
                           "-z", point, "--", "plugins", env=env).split("\0") for point in points]
            changed |= set(differs[0]).intersection(*differs[1:])
    return changed - {""}


def comparison_points() -> list[str] | None:
    """The newest fetched `main`, then each commit where this branch left it.

    While a merge is not committed, the commits being merged count as part of the branch, as they
    will once it is committed. There is more than one place where the branch left `main` only when
    each was merged into the other. None where git cannot say. That is a failure in CI, where nobody
    would read a note.
    """
    try:
        main_commit = git("rev-parse", "--verify", f"refs/remotes/{MAIN}").strip()
        # Read as a file: it has a line for each commit being merged, and `rev-parse` gives the first.
        merge_head = ROOT / git("rev-parse", "--git-path", "MERGE_HEAD").strip()
        merging = merge_head.read_text("utf-8", "surrogateescape").split() if merge_head.is_file() else []
        return [main_commit, *git("merge-base", "--all", main_commit, "HEAD", *merging).split()]
    except GitError as exc:
        problem = f"cannot find where this branch left {MAIN} ({exc})"
        if os.environ.get("CI", "").lower() not in ("", "false"):
            fail(f"plugin versions: {problem} — the checkout needs {MAIN} and the full history")
        else:
            print(f"note: plugin versions were not compared: {problem}")
        return None


def check_plugin_versions() -> None:
    """A plugin that this branch changes has a higher version than the one on `main`.

    An installed plugin is updated by its version, so a change released without a new one may never
    reach an installed copy. The version is compared with the newest `main`, not with where the
    branch started, because another branch may have released the same version since.
    """
    # First and without git, so that a badly written version is reported whatever git does.
    versions: dict[str, str] = {}
    for name in PLUGIN_NAMES:
        path = plugin_json(name)
        plugin = load_json(path) if os.path.lexists(path) else None  # only git can say if it was removed
        if plugin is None:
            continue
        version = plugin.get("version")
        if version_numbers(version):
            versions[name] = version
        else:
            fail(f"{path.relative_to(ROOT).as_posix()}: version {version!r} is not three whole numbers, "
                 "such as 1.10.0")
    try:
        compare_with_main(versions)
    except (GitError, OSError) as exc:  # the other checks still report what they found
        fail(f"plugin versions: could not compare the plugins with {MAIN} — {exc}")


def compare_with_main(versions: dict[str, str]) -> None:
    """Report each changed plugin whose version in `versions` is not higher than the one on `main`.

    Also report a plugin that has files but no `plugin.json`. One with no files at all was removed.
    """
    points = comparison_points()
    if points is None:
        return
    changed = changed_plugin_files(points)
    for name in PLUGIN_NAMES:
        path = plugin_json(name)
        rel = path.relative_to(ROOT).as_posix()
        if not os.path.lexists(path) and plugin_files(name):
            fail(f"{rel}: missing")
        if name not in versions or not any(file.startswith(f"plugins/{name}/") for file in changed):
            continue
        released = version_at(points[0], rel)
        released_numbers = version_numbers(released)
        if released_numbers and version_numbers(versions[name]) <= released_numbers:
            fail(f"{rel}: plugin '{name}' has changed, and its version {versions[name]} is not higher "
                 f"than {released} on {MAIN} — an installed copy may never get the change")
    print(f"plugin versions compared with {MAIN} at {points[0][:7]}")


def main() -> int:
    check_manifests()
    check_skills()
    check_skill_counts()
    check_relative_links()
    check_template_links()
    check_portability()
    check_commit_scope()
    check_shell_commands()
    check_gate_coverage()
    check_plugin_isolation()
    check_adapters()
    check_licenses()
    check_locked_rules()
    check_plugin_versions()
    check_brain_invariants()
    if errors:
        print(f"✘ {len(errors)} problem(s):\n")
        for message in errors:
            print(f"  • {message}")
        return 1
    print("✔ repository structure checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
