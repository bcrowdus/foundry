# How Foundry Fits Together

Four plugins published out of one repository: `foundry-brain` and `foundry-python`, which hold
knowledge capture and Python standards, `foundry-productivity`, added on 2026-11-15 for the writing
tools and session handoff every project can use, and `foundry-flow`, the change pipeline. This
document explains the seams — what each plugin owns, why they cannot reach each other, and which
design decisions were deliberate.

**This document does not ship.** It lives at the repository root, which no installed plugin can read;
the measured rows a running skill depends on are copied into `plugins/foundry-brain/MECHANICS.md`.
See [Verified mechanics](#verified-mechanics) for the full record and why it was not duplicated
wholesale.

For the boundaries themselves see [shared/PRECEDENCE.md](shared/PRECEDENCE.md). For getting a project
running see [docs/getting-started.md](docs/getting-started.md).

## Why separate plugins out of one repository

At 1.0.0, Foundry was a single `foundry` plugin. That imposed something nobody asked for:
installing any part installed all of it. A project that wanted a brain got twenty-six commands and a
delivery framework with them. Splitting at 2.0.0 keeps one repository — one place to change a shared
idea, one validation gate — while letting each plugin install and version alone.

> **Corrected 2026-09-12.** This section previously argued for one plugin and stated "there is no
> per-component version pinning any more. All three move together," calling that a feature for a solo
> developer and a loss for a project returned to in a year. The second half was right: each plugin
> versions independently from 2.0.0, and that loss is recovered.

The cost of splitting, stated plainly: **the command prefix is the plugin name, so it changed.**
`/foundry:query-brain` became `/foundry-brain:query-brain`. There is no arrangement where three
separately-installable plugins share one prefix — separate installability is exactly what costs the
single namespace. Skill *names* are untouched.

`foundry-productivity` and `foundry-flow` were added after the split, each as its own plugin, so a
project that wants only one of them installs nothing else. A third plugin from the split,
`foundry-sdlc`, a role-and-agent delivery flow, was removed on 2026-12-27: `foundry-flow` replaced
it. `marketplace.json`'s `renames` field maps `foundry-sdlc` to `null`, and a 1.x `foundry` install
follows the same chain.

Every plugin has the layout described under
[Procedures, extension files and shared copies](#procedures-extension-files-and-shared-copies).

## How content is reached

`${CLAUDE_PLUGIN_ROOT}` resolves to the install directory of **the plugin whose skill is running** —
not the repository, and not a shared parent. Each plugin's content sits directly at its own root:

```
foundry-brain         ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, PROCEDURES.md, MECHANICS.md,
                                              procedures/, prompts/, templates/, migrations/, skills/
foundry-python        ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, PROCEDURES.md, FRAMEWORK.md,
                                              DELIVERY.md, procedures/, guides/, rubrics/, templates/,
                                              agents/, skills/
foundry-productivity  ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, PROCEDURES.md,
                                              procedures/, templates/, skills/, tools/
foundry-flow          ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, PROCEDURES.md,
                                              procedures/, templates/, skills/, tools/
```

A plugin installs as an **isolated copy of its own directory**. Verified against the install cache:
`~/.claude/plugins/cache/<marketplace>/<plugin>/<version>/` holds that plugin's files and nothing
else — no siblings, no repository root. So a sibling's files and every repository-root document are
out of reach, and reaching for one fails *silently*: the path resolves to nothing and the skill
carries on as though it had read the file. `scripts/validate_repo.py` rejects any
`${CLAUDE_PLUGIN_ROOT}/<x>` where `<x>` does not exist inside the plugin that wrote it.

`${CLAUDE_PROJECT_DIR}` resolves to the consuming project. **These two are the only variables
Claude Code substitutes.** A skill that invents its own token silently reads nothing.

Substitution is also the only thing that happens, and it happens in one place: **the skill loader.**
Both variables expand in skill content. Neither expands in a project-local `.claude/agents/` file,
and neither expands inside a tool argument — `Read("${CLAUDE_PLUGIN_ROOT}/python/RULES.md")` looks
for a directory literally named `${CLAUDE_PLUGIN_ROOT}`. Measured, not assumed: see
[Verified mechanics](#verified-mechanics).

The history here is worth keeping, because the hazard inverted twice. As three separate plugins, a
brain skill saying `${CLAUDE_PLUGIN_ROOT}/RULES.md` reached the brain's ruleset. Merged into one
plugin at 1.0.0, that same string reached Foundry's root `RULES.md` — a real file with no numbered
rules in it — so the skill loaded something plausible and proceeded under rules it never read. Every
path was component-scoped (`${CLAUDE_PLUGIN_ROOT}/brain/RULES.md`) for exactly that reason. Split
again at 2.0.0, the component segment became the error: `${CLAUDE_PLUGIN_ROOT}/brain/RULES.md` from
inside `foundry-brain` now points at a `brain/` subdirectory that does not exist. The paths are back
to their pre-1.0.0 shape, and the check that guards them is stricter than either earlier rule — it
tests existence rather than matching a list of names.

Two cross-plugin needs survive, and neither is a path:

| Need | How it is met |
|---|---|
| Shared documents | Each has one source in `shared/` and a byte-identical copy in every plugin that needs it, checked (see below) |
| "Is a sibling present?" | The consuming project's `CLAUDE.md` declaration — a `<brain-root>` line, a `## Python Standards` block, a `## Writing` block — never a filesystem test |

## Procedures, extension files and shared copies

Three parts of the layout come from the reorganization of 2026-11-15, and every plugin has all three.

**A skill's steps live in a procedure.** Each plugin has a `procedures/` folder, one file per
procedure, and a `PROCEDURES.md` that lists each one with a line on when to use it. A `SKILL.md` or
agent file holds its frontmatter and one line, "Follow `${CLAUDE_PLUGIN_ROOT}/procedures/<name>.md`
exactly." The frontmatter is the only part that belongs to Claude Code. A procedure names the
action, never the tool, and carries no plugin-root variable as a path, so another agent tool can
read and follow it; `PROCEDURES.md` is how that tool finds one, since it has no skill
`description` to search. `validate_repo.py` checks that an adapter file holds nothing past its
pointer, and that the procedure it points at exists.

**A project extends a plugin with a file of its own.** Each plugin reads one extension file the
project owns — `BRAIN-RULES.md`, `PYTHON-RULES.md`, `WRITING-RULES.md`, `FLOW-RULES.md` — after its
own `RULES.md`, and the project's file wins where they conflict. The file has an `## Added` section
for local rules and a `## Changed` section naming each plugin rule it replaces and why. A few rules
in each plugin are **locked**: listed in a `## Locked rules` table in that plugin's `RULES.md`,
they may be made stricter but never replaced, from the extension file or from `CLAUDE.md`. Each
plugin ships its extension file as a template. The full rules are in
[shared/PRECEDENCE.md](shared/PRECEDENCE.md), *Extending a plugin from the project*.

**A shared document is copied, never reached.** A plugin cannot read a sibling's files, so a
document two plugins need is copied into each:

| Source in `shared/` | Copied into |
|---|---|
| `PRECEDENCE.md` | every plugin |
| `tools/glossary_terms.py` | `foundry-productivity`, `foundry-flow` |
| `procedures/in-laymans-terms.md` | `foundry-productivity`, `foundry-flow` |

The source in `shared/` is the only one edited; `validate_repo.py` holds this table and fails when a
copy is missing or differs by a single byte.

## Discovery

`.claude-plugin/plugin.json` declares where skills and agents live:

```json
// plugins/foundry-brain/.claude-plugin/plugin.json
"skills": ["./skills/"]

// plugins/foundry-python/.claude-plugin/plugin.json
"skills": ["./skills/"],
"agents": ["./agents/python-auditor.md"]
```

There are four of these now, one per plugin, and **each plugin's `name` is its slash-command
prefix** — so a name that disagrees with its directory silently renames every command the plugin
owns. `validate_repo.py` checks that they match. Paths inside a `plugin.json` are relative to its own
plugin, never to the repository.

`skills` adds to the default `skills/` scan; `agents` replaces it. Skill names come from each
`SKILL.md`'s own frontmatter, not from the manifest.

The two fields do not take the same kind of value: **`skills` accepts directories, `agents` accepts
file paths.** A directory in `agents` fails validation outright.

> **Corrected 2026-08-16.** This section previously showed `"agents": ["./python/agents/"]`, matching
> what `plugin.json` shipped. `claude plugin validate . --strict` rejected it with
> `plugins[0] plugin.json → agents: Invalid input`; the plugin could not be validated in that state.
> Both the manifest and this snippet now name the file.

`.claude-plugin/marketplace.json` is what Claude Code reads at the repository root. It lists the
four plugins by relative path (`"source": "./plugins/foundry-brain"`) — the same pattern the official
marketplace uses for its 53 in-repository plugins — plus a `renames` map for old names.

`.claude-plugin/manifest.json` is a **registry, not a loader**. Claude Code does not read it. It
records which skills belong to which plugin, where each plugin's rules live, and how
the cross-plugin composition is meant to work, so a maintainer can see the whole picture in one file.
Keeping it accurate is a maintenance duty, not a functional requirement.

## Verified mechanics

Measured 2026-08-16 against this tree, loaded with `--plugin-dir` on Claude Code 2.1.224. Full
transcripts and method are in git history, as `docs/smoke-test-results.md`. Until this date
the three claims marked below were asserted by this document and never tested; one of them was wrong.

| Mechanic | Status |
|---|---|
| `skills:` frontmatter preloads the skill's full body into the agent | **Verified** |
| `disallowedTools: Skill` removes the Skill tool from the agent's schema | **Verified** — absent, not merely discouraged |
| Both survive a Workflow spawn via `agentType: '<role>'` | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside preloaded skill content | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside a generated `.claude/agents/*.md` | **False** — it does not |

The last row is the one that bites. A project agent's `@${CLAUDE_PLUGIN_ROOT}/…` import pulls in
nothing, and every `${CLAUDE_PLUGIN_ROOT}` path in its instruction text is unusable by its own tools. So a
project's agent file should carry no plugin paths at all: what the agent must reach, it reaches
through a preloaded skill.

**Measured against an installed copy, 2026-08-17.** The rows above were measured with
`--plugin-dir`. Re-run against `foundry@foundry-marketplace` 1.0.0 installed from GitHub, path
expansion still holds: preloaded skill text arrives with paths resolved to
`~/.claude/plugins/cache/foundry-marketplace/foundry/<version>/…`, and `Read` on them succeeds. The
version-stamped install path is not a problem for skills — only for anything that hardcodes it,
which is why nothing does.

The plugin's agent loads as **`foundry:python-auditor`** — plugin-namespaced. `claude plugin details`
reports `Agents (0)` for an agent declared by explicit file path; that is a reporting gap in the
CLI, not a load failure, confirmed by the agent being spawnable.

| Mechanic | Status |
|---|---|
| A `Grep` or `Glob` tool exists | **False** — Claude Code 2.1.224 has neither, in any session |

Still unmeasured, recorded rather than assumed:

- **`disable-model-invocation: true` cannot be preloaded.** Not tested.
- **Whether `Grep`/`Glob` exist in other Claude Code builds.** Measured only on 2.1.224. If a later
  build reintroduces them, these rows change with a new measurement; nothing depends on their absence.

## How Foundry is written

Every document this repository publishes follows one vocabulary standard, stated in
[AGENTS.md](AGENTS.md): no words that name parts of a document from an editor's point of view, such
as `prose`, `copy`, `boilerplate`, `scaffolding` or `cadence`. It binds the person or agent
**editing** any file here, whichever plugin it is in.

## Precedence

```
project CLAUDE.md and extension file  >  plugin RULES.md  >  PRECEDENCE.md  >  skill default
```

A locked rule is the one exception: the project level may make it stricter but not replace it.

Foundry's own rules sit **below** the plugins deliberately. A plugin ruleset is specific and
numbered, and its procedures cite rules by index — `foundry-brain`'s rule 13, rule 18.
`PRECEDENCE.md` is general. A general statement must never override a specific rule a running
procedure reads by number, so `PRECEDENCE.md` arbitrates between plugins and says nothing else.

> **Corrected 2026-11-15.** This section read "project CLAUDE.md > component RULES.md > Foundry
> RULES.md > skill default" and named a root `RULES.md` and `brain/RULES.md`. Both names are from
> the single plugin before 2.0.0: the root `RULES.md` became `shared/PRECEDENCE.md`, and each
> plugin's ruleset sits at its own root. The extension file and locked rules came with the
> reorganization.

## Graceful degradation

A plugin may be absent. Procedures check before promising a section, warn, and continue. No skill
hard-depends on another plugin, and no plugin reads another's files — they refer to each other by
skill name, which is why removing one degrades rather than breaks.

## What consolidation changed

| Change | Reason |
|---|---|
| Codex adapter dropped | Out of scope for this plugin. `${CLAUDE_PLUGIN_ROOT}` has no Codex equivalent, so a Codex variant needs its own treatment rather than a shared file |
| Skills moved out of `.claude/skills/` | A plugin's skills must sit where `plugin.json` declares them; `.claude/skills/` is a project-local convention |
| One version for all three plugins | Single point of change, at the cost of per-project pinning |

## Extending

**A Python rubric:** add `plugins/foundry-python/rubrics/L2-<name>.md` and reference it from
[foundry-python's RULES.md](plugins/foundry-python/RULES.md). Projects pick it up on their next
session.

**A skill in any plugin:** write the procedure in the plugin's `procedures/`, list it in its
`PROCEDURES.md`, and add `skills/<name>/SKILL.md` holding the frontmatter and the pointer line.
Discovery is automatic; update the plugin's `README.md` and `.claude-plugin/manifest.json`.

In every case, a skill reaches its own plugin's content through `${CLAUDE_PLUGIN_ROOT}/<path>`, with
no component folder in between, and never a sibling's.

> **Corrected 2026-11-15.** This section gave paths under `python/`, `sdlc/` and `brain/`, and said
> to reach content through `${CLAUDE_PLUGIN_ROOT}/<component>/`. Those are the single plugin's paths
> from before 2.0.0; since the split a component folder is a defect (the repository's `AGENTS.md`).
> It also had no procedure step, which the reorganization added.
