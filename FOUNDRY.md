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

That component segment matters more than it looks. When these were separate plugins, a brain skill
saying `${CLAUDE_PLUGIN_ROOT}/RULES.md` reached the brain's ruleset. Merged, the same string
reaches Foundry's root `RULES.md` — a real file, with no numbered rules in it — so the skill loads
something plausible and proceeds under rules it never read. Every path in every copied skill is
component-scoped for exactly this reason.

## Discovery

`.claude-plugin/plugin.json` declares where skills and agents live:

```json
"skills": ["./brain/skills/", "./python/skills/", "./sdlc/skills/"],
"agents": ["./python/agents/"]
```

`skills` adds to the default `skills/` scan; `agents` replaces it. Skill names come from each
`SKILL.md`'s own frontmatter, not from the manifest.

`.claude-plugin/manifest.json` is a **registry, not a loader**. Claude Code does not read it. It
records which skills belong to which component and where each component's rules and role cards
live, so a skill can reason about what else is installed. Keeping it accurate is a maintenance
duty, not a functional requirement.

## Agent generation

`create-agent` composes an agent from four inputs: the role card in
`sdlc/docs/sdlc/agent-roles/`, the role's own skill, optional Python standards, and optional brain
integration. It renders a `.jinja2` template by substitution — there is no Jinja2 engine; the skill
is a model and does the substitution itself.

Every generated agent carries:

```yaml
skills:
  - foundry:<role>
disallowedTools: Skill
```

These are one mechanism, not two independent settings. Preloading injects the skill's full content
at agent startup; denying the `Skill` tool then stops the agent reaching for anything else. The
agent still holds `Read`, `Grep`, `Glob` and can consult files freely — what it cannot do is invoke
a skill outside its role.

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
