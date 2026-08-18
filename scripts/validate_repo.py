#!/usr/bin/env python3
"""Structural checks for the Foundry plugin repository.

Deterministic, dependency-light checks that `claude plugin validate` does not make, plus the
ones it does make that we do not want to depend on a CLI (and an auth session) to catch. Every
failure here is a defect that has actually shipped at least once.

Run:  python3 scripts/validate_repo.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = ROOT / ".claude-plugin" / "plugin.json"
MARKETPLACE_JSON = ROOT / ".claude-plugin" / "marketplace.json"
MANIFEST_JSON = ROOT / ".claude-plugin" / "manifest.json"
CONTRACT_SCHEMA = ROOT / "sdlc" / "docs" / "sdlc" / "task-contract.schema.json"
CONTRACT_DOC = ROOT / "sdlc" / "docs" / "sdlc" / "task-contract.md"
TEMPLATE_DIR = ROOT / "sdlc" / "skills" / "create-agent" / "templates"

# marketplace.json accepts these at the top level; anything else is ignored at load time and
# is reported as a warning by `claude plugin validate --strict`.
MARKETPLACE_TOP_LEVEL = {"name", "description", "version", "owner", "plugins", "metadata"}

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def load_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text())
    except FileNotFoundError:
        fail(f"{path.relative_to(ROOT)}: missing")
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)}: invalid JSON — {exc}")
    return None


def check_manifests() -> None:
    plugin = load_json(PLUGIN_JSON)
    marketplace = load_json(MARKETPLACE_JSON)
    load_json(MANIFEST_JSON)  # registry only; parse is the whole check
    if plugin is None or marketplace is None:
        return

    for field in ("name", "version", "description"):
        if not plugin.get(field):
            fail(f"plugin.json: required field '{field}' is missing or empty")

    # `skills` takes directories; `agents` takes files. Shipping a directory in `agents` fails
    # `claude plugin validate --strict` outright — it did, in v1.0.0.
    for entry in plugin.get("skills", []):
        path = ROOT / entry
        if not path.is_dir():
            fail(f"plugin.json skills: '{entry}' is not a directory that exists")
    for entry in plugin.get("agents", []):
        path = ROOT / entry
        if entry.endswith("/") or path.is_dir():
            fail(f"plugin.json agents: '{entry}' is a directory; this field takes file paths")
        elif not path.is_file():
            fail(f"plugin.json agents: '{entry}' does not exist")

    unknown = set(marketplace) - MARKETPLACE_TOP_LEVEL
    if unknown:
        fail(
            "marketplace.json: unknown top-level field(s) "
            f"{sorted(unknown)} — ignored at load, and --strict treats them as errors"
        )

    versions = {plugin.get("version"), marketplace.get("version")}
    if len(versions) != 1:
        fail(f"plugin.json and marketplace.json disagree on version: {sorted(map(str, versions))}")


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


def check_skills() -> None:
    plugin = load_json(PLUGIN_JSON) or {}
    declared_dirs = [ROOT / d for d in plugin.get("skills", [])]
    seen: dict[str, Path] = {}
    for directory in declared_dirs:
        if not directory.is_dir():
            continue
        for skill_md in sorted(directory.glob("*/SKILL.md")):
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
                fail(f"duplicate skill name '{name}': {rel} and {seen[name]}")
            elif name:
                seen[name] = rel


def check_agent_templates() -> None:
    """Every generated role agent must keep the narrowing contract and carry no plugin paths.

    Both rules exist because they were broken: templates once emitted @${CLAUDE_PLUGIN_ROOT}
    imports that silently resolved to nothing inside a project's .claude/agents/ file.
    """
    templates = sorted(TEMPLATE_DIR.glob("*-agent.md.jinja2"))
    if not templates:
        fail(f"{TEMPLATE_DIR.relative_to(ROOT)}: no agent templates found")
    for template in templates:
        rel = template.relative_to(ROOT)
        text = template.read_text()
        meta = frontmatter(template)
        if meta.get("disallowedTools") != "Skill":
            fail(f"{rel}: frontmatter must keep 'disallowedTools: Skill'")
        if "skills:" not in text.split("---\n", 2)[1]:
            fail(f"{rel}: frontmatter must declare a 'skills:' list")
        tools = [t.strip() for t in meta.get("tools", "").split(",") if t.strip()]
        if "Skill" in tools:
            fail(f"{rel}: 'Skill' must not appear in tools:")
        for absent in ("Grep", "Glob"):
            if absent in tools:
                fail(f"{rel}: declares '{absent}', which is not a tool in Claude Code 2.1.x")
        if "CLAUDE_PLUGIN_ROOT" in text:
            fail(
                f"{rel}: contains ${{CLAUDE_PLUGIN_ROOT}} — the variable is not expanded in a "
                "project's agent definition, so the path would be dead text"
            )
        for opener, closer in (("{%", "%}"), ("{{", "}}")):
            if text.count(opener) != text.count(closer):
                fail(f"{rel}: unbalanced {opener} … {closer} markers")


def check_contract_schema() -> None:
    schema = load_json(CONTRACT_SCHEMA)
    if schema is None:
        return
    try:
        import jsonschema
    except ImportError:
        fail("jsonschema is not installed; cannot compile task-contract.schema.json")
        return
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
    except jsonschema.exceptions.SchemaError as exc:
        fail(f"task-contract.schema.json: not a valid schema — {exc.message}")
        return
    match = re.search(r"## Example\s*```json\n(.*?)\n```", CONTRACT_DOC.read_text(), re.S)
    if not match:
        fail("task-contract.md: no ```json example block found under '## Example'")
        return
    try:
        example = json.loads(match.group(1))
    except json.JSONDecodeError as exc:
        fail(f"task-contract.md: example is not valid JSON — {exc}")
        return
    for error in jsonschema.Draft202012Validator(schema).iter_errors(example):
        fail(f"task-contract.md example: {error.message} (at {list(error.path) or 'root'})")
    # The schema cannot express this: evidence points at criteria by 1-based index.
    criteria = example.get("acceptance_criteria", [])
    for entry in example.get("evidence", []):
        index = entry.get("criterion")
        if isinstance(index, int) and not 1 <= index <= len(criteria):
            fail(f"task-contract.md example: evidence criterion {index} is out of range")


LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:", "#", "${")


def check_relative_links() -> None:
    """Relative links must resolve — except inside templates/.

    A template's links describe paths in the *consuming* project (`../archive/<date>-topic.md`),
    not paths in this repository, so resolving them here would be meaningless.
    """
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts or "templates" in md.parts:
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


def main() -> int:
    check_manifests()
    check_skills()
    check_agent_templates()
    check_contract_schema()
    check_relative_links()
    if errors:
        print(f"✘ {len(errors)} problem(s):\n")
        for message in errors:
            print(f"  • {message}")
        return 1
    print("✔ repository structure checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
