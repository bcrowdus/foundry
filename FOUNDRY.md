# How Foundry Fits Together

Three rulesets that grew up separately, packaged as one plugin. This document explains the seams —
what each component owns, how they reach each other, and which design decisions were deliberate.

For the boundaries themselves see [RULES.md](RULES.md). For getting a project running see
[docs/getting-started.md](docs/getting-started.md).

## Why one plugin

The three repositories drifted. Each carried its own marketplace, its own version, its own install
step, and the same idea implemented twice — the SDLC's `scribe`/`curator` pair and the brain's
`brain-dump`/`digest-brain` pair were the same capture-then-curate pattern in different words.

Consolidating fixed that at the cost of one property worth naming: **there is no per-component
version pinning any more.** All three move together. For a solo developer that is a feature; it is
a real loss for a project you return to in a year, and it is why the standalone repositories were
frozen rather than deleted.

## How content is reached

`${CLAUDE_PLUGIN_ROOT}` resolves to the plugin's install directory. Every component sits one
segment below it:

```
${CLAUDE_PLUGIN_ROOT}/brain/     RULES.md, prompts/, templates/, skills/
${CLAUDE_PLUGIN_ROOT}/python/    RULES.md, guides/, rubrics/, templates/, agents/, skills/
${CLAUDE_PLUGIN_ROOT}/sdlc/      RULES.md, docs/sdlc/, skills/
```

`${CLAUDE_PROJECT_DIR}` resolves to the consuming project. **These two are the only variables
Claude Code substitutes.** A skill that invents its own token silently reads nothing.

Substitution is also the only thing that happens, and it happens in one place: **the skill loader.**
Both variables expand in skill content. Neither expands in a project-local `.claude/agents/` file,
and neither expands inside a tool argument — `Read("${CLAUDE_PLUGIN_ROOT}/python/RULES.md")` looks
for a directory literally named `${CLAUDE_PLUGIN_ROOT}`. Measured, not assumed: see
[Verified mechanics](#verified-mechanics).

That component segment matters more than it looks. When these were separate plugins, a brain skill
saying `${CLAUDE_PLUGIN_ROOT}/RULES.md` reached the brain's ruleset. Merged, the same string
reaches Foundry's root `RULES.md` — a real file, with no numbered rules in it — so the skill loads
something plausible and proceeds under rules it never read. Every path in every copied skill is
component-scoped for exactly this reason.

## Discovery

`.claude-plugin/plugin.json` declares where skills and agents live:

```json
"skills": ["./brain/skills/", "./python/skills/", "./sdlc/skills/"],
"agents": ["./python/agents/python-auditor.md"]
```

`skills` adds to the default `skills/` scan; `agents` replaces it. Skill names come from each
`SKILL.md`'s own frontmatter, not from the manifest.

The two fields do not take the same kind of value: **`skills` accepts directories, `agents` accepts
file paths.** A directory in `agents` fails validation outright.

> **Corrected 2026-08-16.** This section previously showed `"agents": ["./python/agents/"]`, matching
> what `plugin.json` shipped. `claude plugin validate . --strict` rejected it with
> `plugins[0] plugin.json → agents: Invalid input`; the plugin could not be validated in that state.
> Both the manifest and this snippet now name the file.

`.claude-plugin/manifest.json` is a **registry, not a loader**. Claude Code does not read it. It
records which skills belong to which component and where each component's rules and role cards
live, so a skill can reason about what else is installed. Keeping it accurate is a maintenance
duty, not a functional requirement.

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
nothing, and every `${CLAUDE_PLUGIN_ROOT}` path in its prose is unusable by its own tools. Role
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
[sdlc/RULES.md](sdlc/RULES.md) section 1.

**A brain skill:** add `brain/skills/<name>/SKILL.md`. Discovery is automatic; update
`brain/README.md` and `manifest.json`.

In all three cases, reach component content through `${CLAUDE_PLUGIN_ROOT}/<component>/`. That
convention is what keeps the components separable.
