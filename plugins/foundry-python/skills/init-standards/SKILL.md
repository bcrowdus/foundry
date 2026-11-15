---
name: init-standards
description: Bootstrap a project to use the Python standards framework — write the CLAUDE.md declaration block, vendor the ruff/pyright/pytest gate config, and create the rubrics directories. Use when the user wants to set up, initialize, adopt, or add the Python standards or rubric framework to a project.
---

# Initialize Standards in a Project

Create the configuration a consuming project needs, so the only per-project setup is running this
once. Read [${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md) and
[${CLAUDE_PLUGIN_ROOT}/rubrics/README.md](${CLAUDE_PLUGIN_ROOT}/rubrics/README.md) first.

This skill only creates things. It never audits, never edits source, and never touches a project
other than this one.

**The dividing line it implements: guidance plugs in, anything a tool executes gets vendored.** CI
cannot read plugin files, so gate config is copied into the repository. Guides and L0/L1 rubrics
stay in the plugin, where one update reaches every project.

## Steps

1. **Refuse to re-initialize.** If a `## Python Standards` block already exists in `CLAUDE.md`, or
   `rubrics/` is already present, stop. Report what is there and what is missing, and offer to fill
   only the gaps. Never overwrite an existing declaration — the overrides table in particular
   represents decisions you did not make.

2. **Detect what the project already has** rather than assuming: the source and test roots, whether
   `pyproject.toml` exists, which of ruff / pyright / pytest / coverage are already configured, and
   the dependency manager in use. Say what you found; do not ask about anything you can see.

   **Record separately whether the gate could run today.** A greenfield project can take the
   declaration and the tool config before it has anything to run them against. Check each, and keep
   the list for step 7:

   | Prerequisite | How to check |
   |---|---|
   | A `[project]` table in `pyproject.toml` | Read it |
   | A dependency manager in use | `uv.lock`, `poetry.lock`, or a `[tool.uv]` / `[tool.poetry]` table |
   | A committed lockfile | The lockfile exists and is not gitignored — L0-11 and L1-19 both require it |
   | An importable package at the source root | A directory with `__init__.py`, or a declared package in `[project]` |
   | The gate tools installed | `ruff --version`, `pyright --version`, `pytest --version` |
   | At least one test | Any `test_*.py` under the test root |

3. **Vendor the gate config.** Merge
   [${CLAUDE_PLUGIN_ROOT}/templates/pyproject-tooling.toml](${CLAUDE_PLUGIN_ROOT}/templates/pyproject-tooling.toml)
   into the project's `pyproject.toml`, and copy
   [${CLAUDE_PLUGIN_ROOT}/templates/.pre-commit-config.yaml](${CLAUDE_PLUGIN_ROOT}/templates/.pre-commit-config.yaml)
   to the project root.

   **Merge, never replace.** Where the project already configures a tool, keep its settings and
   report each difference from the template rather than silently overwriting — an existing `ruff`
   select list is a decision someone made.

   **Replace every line the template marks `PATH` with what step 2 detected.** The template names
   an example layout — a package folder `app` at the root — and a project rarely matches it. A
   pyright `include` naming a folder that does not exist checks nothing, and nothing reports it, so
   a copied example path produces a gate that passes while checking nothing.

   | Setting | Gets | Package at the root (`app/`) | `src` layout (`src/ops/`) |
   |---|---|---|---|
   | ruff `src` | The folders imports are resolved from | `["app", "tests"]` | `["src", "tests"]` |
   | ruff isort `known-first-party` | The package name — what follows `import` | `["app"]` | `["ops"]` |
   | pyright `include` | Exactly the folders the gate checks | `["app", "tests"]` | `["src/ops", "tests"]` |
   | pytest `testpaths` | The test folder | `["tests"]` | `["tests"]` |
   | The `alembic/versions` entries in ruff and pyright | Kept only where `alembic/` exists | — | — |

   **Where the repository holds Python outside the detected source and test folders**, leave it
   out of `include` rather than widening the gate to cover it, and report how many files that is
   and where. Bringing existing code under the gate is the staged adoption in
   [${CLAUDE_PLUGIN_ROOT}/guides/12-tooling.md](${CLAUDE_PLUGIN_ROOT}/guides/12-tooling.md), not
   part of initializing.

   **If a source or test folder could not be detected, stop before merging** and say which one.
   Do not fall back to the template's `app`.

   After merging, confirm every path in pyright `include`, ruff `src`, and pytest `testpaths`
   exists, and that no `PATH` comment is left in the project's `pyproject.toml`.

4. **Create `rubrics/` and `rubrics/L3/`.** Do not create an L2 file: rubric layers earn their
   existence from real findings, and an empty L2 file invites speculative items that
   [`promote-finding`](../promote-finding/SKILL.md) exists to prevent.

5. **Write the `CLAUDE.md` block** from
   [${CLAUDE_PLUGIN_ROOT}/templates/consuming-CLAUDE.md](${CLAUDE_PLUGIN_ROOT}/templates/consuming-CLAUDE.md),
   with the bracketed values filled in from what you detected in step 2. **Append to an existing
   `CLAUDE.md`; never rewrite the file.** Do not copy framework rules into it — reference them by
   ID. A stale copy is worse than no copy.

6. **Do not `git init`, and do not commit.** If the project is already a repository, leave the new
   files unstaged for the human to review.

7. **Report:** the source and test roots detected, files created and files merged (with every
   difference kept from the project's existing config), the gate commands written into the
   declaration, and what comes next — design with
   [`architect-feature`](../architect-feature/SKILL.md), grade with
   [`rubric-audit`](../rubric-audit/SKILL.md).

   List every path written into the tool settings, and any Python left outside them.

   **Where any step 2 prerequisite is missing, say the gate cannot run yet, and list what is
   missing before you say what comes next.** Writing the declaration is not the same as having a
   working gate, and a report that implies otherwise sends someone to `rubric-audit` to be told the
   command failed. Name each gap and what would close it; do not choose the dependency manager, do
   not run `uv init` or `poetry init`, and do not install anything. The choice is the project's, and
   the point of the list is to hand it over informed.

## Optional, only when asked

- **A project-level agent.** Copy [${CLAUDE_PLUGIN_ROOT}/agents/python-auditor.md](${CLAUDE_PLUGIN_ROOT}/agents/python-auditor.md)
  into the project's `.claude/agents/` as a starting point for one that carries domain context. The
  plugin's own agent works without this; a project defines its own when it has something to add.
- **A CI workflow.** Generate one running the same gate commands the declaration names, so the gate
  a human runs and the gate CI runs cannot drift.

## Rules

- **Never edit the plugin's files** from a consuming project. L0, L1, and the guides are the
  framework's; a project changes them by pull request, deliberately.
- **Never write an override the human did not ask for.** An empty overrides table is the correct
  starting state.
- **Never guess the coverage floor.** Default to 80 and say that is what you used, so an unwanted
  default gets corrected rather than absorbed.
