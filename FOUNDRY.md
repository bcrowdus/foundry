# How Foundry Fits Together

Three rulesets that grew up separately, published as three plugins out of one repository. This
document explains the seams — what each plugin owns, why they cannot reach each other, and which
design decisions were deliberate.

**This document does not ship.** It lives at the repository root, which no installed plugin can read;
the measured rows a running skill depends on are copied into `plugins/foundry-brain/MECHANICS.md` and
`plugins/foundry-sdlc/MECHANICS.md`. See [Verified mechanics](#verified-mechanics) for the full record
and why it was not duplicated wholesale.

For the boundaries themselves see [shared/PRECEDENCE.md](shared/PRECEDENCE.md). For getting a project
running see [docs/getting-started.md](docs/getting-started.md).

## Why three plugins out of one repository

The three original repositories drifted. Each carried its own marketplace, its own version, its own
install step, and the same idea implemented twice — the SDLC's `scribe`/`curator` pair and the
brain's `brain-dump`/`digest-brain` pair were the same capture-then-curate pattern in different
words. Consolidating into a single `foundry` plugin at 1.0.0 fixed that.

It also imposed something nobody asked for: installing any part installed all of it. A project that
wanted a brain got twenty-six commands and an SDLC framework. Splitting at 2.0.0 keeps one
repository — one place to change a shared idea, one validation gate over all three — while letting
each plugin install and version alone.

> **Corrected 2026-09-12.** This section previously argued for one plugin and stated "there is no
> per-component version pinning any more. All three move together," calling that a feature for a solo
> developer and a loss for a project returned to in a year. The second half was right: each plugin
> versions independently from 2.0.0, and that loss is recovered. The standalone repositories stay
> frozen regardless — they are frozen because their content lives here now, not because of pinning.

The cost of splitting, stated plainly: **the command prefix is the plugin name, so it changed.**
`/foundry:query-brain` became `/foundry-brain:query-brain`. There is no arrangement where three
separately-installable plugins share one prefix — separate installability is exactly what costs the
single namespace. Skill *names* are untouched, and `marketplace.json`'s `renames` field carries a
1.x `foundry` install forward to `foundry-sdlc`.

## How content is reached

`${CLAUDE_PLUGIN_ROOT}` resolves to the install directory of **the plugin whose skill is running** —
not the repository, and not a shared parent. Each plugin's content sits directly at its own root:

```
foundry-brain    ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, MECHANICS.md,
                                         prompts/, templates/, migrations/, skills/
foundry-python   ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, FRAMEWORK.md, DELIVERY.md,
                                         guides/, rubrics/, templates/, agents/, skills/
foundry-sdlc     ${CLAUDE_PLUGIN_ROOT}/  RULES.md, PRECEDENCE.md, MECHANICS.md,
                                         docs/sdlc/, templates/, skills/, tools/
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
| Shared arbitration rules | `shared/PRECEDENCE.md` is copied into all three plugins, byte-identical, checked |
| "Is a sibling present?" | The consuming project's `CLAUDE.md` declaration — a `<brain-root>` line, a `## Python Standards` block — never a filesystem test |

## Discovery

`.claude-plugin/plugin.json` declares where skills and agents live:

```json
// plugins/foundry-brain/.claude-plugin/plugin.json
"skills": ["./skills/"]

// plugins/foundry-python/.claude-plugin/plugin.json
"skills": ["./skills/"],
"agents": ["./agents/python-auditor.md"]
```

There are three of these now, one per plugin, and **each plugin's `name` is its slash-command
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
three plugins by relative path (`"source": "./plugins/foundry-brain"`) — the same pattern the official
marketplace uses for its 53 in-repository plugins — plus a `renames` map carrying the old `foundry`
name to `foundry-sdlc`.

`.claude-plugin/manifest.json` is a **registry, not a loader**. Claude Code does not read it. It
records which skills belong to which plugin, where each plugin's rules and role cards live, and how
the cross-plugin composition is meant to work, so a maintainer can see the whole picture in one file.
Keeping it accurate is a maintenance duty, not a functional requirement.

## Agent generation

`create-agent` composes an agent from four inputs: the role card in
`sdlc/docs/sdlc/agent-roles/`, the role's own skill, optional Python standards, and optional brain
integration. It renders a `.jinja2` template by substitution — there is no Jinja2 engine; the skill
is a model and does the substitution itself.

**A generated agent contains no Foundry paths.** It cannot: path variables are not expanded in a
project's agent definitions (see [Verified mechanics](#verified-mechanics)). So the role card is
**inlined** into each template under `## Role`, and everything else an agent needs arrives through
its preloaded skills, whose text does carry resolved absolute paths. The cost is one duplicated
block per role — the card in `agent-roles/` remains the source of truth and the tool-agnostic
artifact; the template holds a copy, and the two are changed in the same edit.

Every generated agent carries:

```yaml
skills:
  - foundry:<role>
disallowedTools: Skill
```

These are one mechanism, not two independent settings. Preloading injects the skill's full content
at agent startup; denying the `Skill` tool then stops the agent reaching for anything else. The
agent still holds `Read` and (except for `story-editor`) `Bash`, and can consult files freely —
what it cannot do is invoke a skill outside its role.

> **Corrected 2026-08-17.** This paragraph read *"The agent still holds `Read`, `Grep`, `Glob` and
> can consult files freely."* Claude Code 2.1.224 has **no `Grep` and no `Glob` tool at all** —
> verified in a plain session with no plugin and no settings file. All five templates and
> `python-auditor` declared both, which was silent dead config; they no longer do. Searching is done
> through `Bash` (`rg`, `grep`). `story-editor` gained `Bash` for this reason: with `Read` and `Edit`
> alone it could not reach a tracker or search anything.

**Scope:** this narrowing applies to the five SDLC role agents. It is not a repository-wide policy.
Skills carry no such restriction, and `python/agents/python-auditor.md` keeps `Skill` in its tools
on purpose, because running the audit → remediate → promote cycle *is* its role.

Two consequences worth knowing:

- A skill with `disable-model-invocation: true` **cannot be preloaded** — preloading draws from the
  same pool the model can invoke. That is why the five role skills carry default frontmatter.
- Because role agents cannot invoke skills, anything a role genuinely needs must be preloaded
  alongside it. A Python code-reviewer gets `rubric-audit` and `review-python`; an architect on a
  Python project gets `architect-feature`; any brain-integrated role gets both `brain-dump` and
  `query-brain`, so the read path carries the same contract as the write path.

## Verified mechanics

Measured 2026-08-16 against this tree, loaded with `--plugin-dir` on Claude Code 2.1.224. Full
transcripts and method in [docs/smoke-test-results.md](docs/smoke-test-results.md). Until this date
the three claims marked below were asserted by this document and never tested; one of them was wrong.

| Mechanic | Status |
|---|---|
| `skills:` frontmatter preloads the skill's full body into the agent | **Verified** |
| `disallowedTools: Skill` removes the Skill tool from the agent's schema | **Verified** — absent, not merely discouraged |
| Both survive a Workflow spawn via `agentType: '<role>'` | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside preloaded skill content | **Verified** |
| `${CLAUDE_PLUGIN_ROOT}` expands inside a generated `.claude/agents/*.md` | **False** — it does not |

The last row is the one that bites. A generated agent's `@${CLAUDE_PLUGIN_ROOT}/…` import pulls in
nothing, and every `${CLAUDE_PLUGIN_ROOT}` path in its instruction text is unusable by its own tools. Role
agents generated before this is fixed run **without their role card**. The remedy is that a
generated agent should carry no plugin paths at all: what an agent must reach, it reaches through a
preloaded skill, and the one thing no skill carries — the role card — is inlined at generation time.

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

- **`disable-model-invocation: true` cannot be preloaded.** Stated above under *Agent generation*.
  Not tested; no role skill sets it, so nothing currently depends on it.
- **Whether `Grep`/`Glob` exist in other Claude Code builds.** Measured only on 2.1.224. If a later
  build reintroduces them, the templates can add them back; nothing depends on their absence.

## How Foundry is written

Every document this repository publishes — plugin rulesets, skill instructions, templates,
migrations, guides, and the design documents under `docs/` — follows one vocabulary standard:
[shared/plain-language.md](shared/plain-language.md).

It rules out words that name parts of a document from an editor's point of view — `prose`, `copy`,
`boilerplate`, `scaffolding`, `cadence`. They read as ordinary English, so nothing flags them, and
they only mean something to someone who edits text for a living. Say the concrete thing instead.

Its source is in `shared/`, and each plugin that writes for a reader (`foundry-productivity`, its
home, and `foundry-sdlc`) carries a byte-identical copy, so no skill reaches a sibling plugin. Until
2026-11-15 it lived inside `foundry-sdlc`, because that plugin owns the Story it was originally
written for. Citing it here makes it a repository-wide standard, which is a claim about who writes
Foundry: the standard binds the person or agent **editing** any file here, whichever plugin it is
in.

## Precedence

```
project CLAUDE.md  >  component RULES.md  >  Foundry RULES.md  >  skill default
```

Foundry's own rules sit **below** the components deliberately. A component ruleset is specific and
numbered, and its skills cite rules by index — `brain/RULES.md` rule 13, rule 18. Foundry's root
document is general. A general statement must never override a specific rule a running skill reads
by number, so the root `RULES.md` arbitrates between components and says nothing else.

## Graceful degradation

A component may be absent. Skills check before promising a section, warn, and continue. No skill
hard-depends on another component, and no component imports another's files — they refer to each
other by skill name, which is why removing one degrades rather than breaks.

## What consolidation changed

| Change | Reason |
|---|---|
| `scribe` and `curator` retired | Duplicated `brain-dump` and `digest-brain`, which are more thorough — dated filenames, sensitive-material routing, drift tracking |
| `high-risk-reviewer` retired | It differed from `code-reviewer` only by requiring a different model or provider. When review runs cross-vendor, the platform supplies that; the role became a depth setting |
| Codex adapter dropped | Out of scope for this plugin. `${CLAUDE_PLUGIN_ROOT}` has no Codex equivalent, so a Codex variant needs its own treatment rather than a shared file |
| Skills moved out of `.claude/skills/` | A plugin's skills must sit where `plugin.json` declares them; `.claude/skills/` is a project-local convention |
| One version for all three | Single point of change, at the cost of per-project pinning |

## Extending

**A Python rubric:** add `python/rubrics/L2-<name>.md` and reference it from `python/RULES.md`.
Projects pick it up on their next session.

**An SDLC role:** write the role card in `sdlc/docs/sdlc/agent-roles/`, the skill in
`sdlc/skills/<role>/`, and a template in `sdlc/skills/create-agent/templates/` carrying
`disallowedTools: Skill` and a `skills:` list. Register it in `manifest.json` and in
[sdlc/RULES.md](plugins/foundry-sdlc/RULES.md) section 1.

**A brain skill:** add `brain/skills/<name>/SKILL.md`. Discovery is automatic; update
`brain/README.md` and `manifest.json`.

In all three cases, reach component content through `${CLAUDE_PLUGIN_ROOT}/<component>/`. That
convention is what keeps the components separable.
