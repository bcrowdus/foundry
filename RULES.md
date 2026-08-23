# Foundry Rules and Precedence

Foundry bundles three rulesets that were written independently. This document does one job:
**arbitrate between them.** It does not restate them, and it does not add rules of its own.

## Precedence Chain (High to Low)

1. **Project-level** — `CLAUDE.md` in the consuming project. Always wins.
2. **Component-level** — `brain/RULES.md`, `python/RULES.md`, `sdlc/RULES.md`. These are the
   authoritative rulesets. Their rules are numbered and skills cite them by number.
3. **Foundry-level** — this file. Applies **only** where two components disagree, or where a
   question falls outside every component's scope.
4. **Skill-level** — defaults baked into an individual skill.

Foundry-level sits *below* component-level deliberately. A component ruleset is specific,
numbered, and referenced by running skills; this file is general. A general statement must never
override a specific rule that a skill reads by index.

## Reaching component content

Every component is one directory below the Foundry install root:

| Directory | Contents |
|------|----------|
| `brain/` | `RULES.md`, `prompts/`, `templates/`, `skills/` |
| `python/` | `RULES.md`, `guides/`, `rubrics/`, `templates/`, `agents/`, `skills/` |
| `sdlc/` | `RULES.md`, `docs/sdlc/`, `skills/` |

**How the install root is named is the runtime's business, not this file's.** Under Claude Code it is
the variable `CLAUDE_PLUGIN_ROOT`, expanded by the skill loader — a skill runs with the consuming
project as its working directory, so it needs the root spelled out; the consuming project root is
`CLAUDE_PROJECT_DIR`. Those two are the only variables Claude Code substitutes, and nothing resolves
a `FOUNDRY_*` token. Another runtime binds its own equivalent. Keeping the binding here and the
paths above runtime-neutral is what lets a second runtime consume this precedence chain unchanged;
see [AGENTS.md](AGENTS.md) for which files may name the variable as a path and which may not.

## Ownership boundaries

Where two components could plausibly claim the same work, this is the split. These are the only
rules this file makes.

### Knowledge capture belongs to brain

`brain/` owns capture, digest, review, and validation of durable knowledge. The SDLC's
`knowledge-capture.md` describes the trust and escalation boundary; it does not describe storage.
A project that wants knowledge capture uses `brain-dump` and `digest-brain`, not a parallel
mechanism.

Reading it back is `query-brain`, which applies `brain/RULES.md` rule 19: the wiki is current, an
`## Evolution` section is history, `raw/` is provenance rather than an answer, and a hedged claim
keeps its hedge.

### Code review has three distinct entry points

| Skill | Question it answers | Verdict |
|-------|--------------------|---------|
| `code-reviewer` (sdlc) | Does this change deliver its Architect packet? | Advisory |
| `review-python` (python) | Is this good Python, per the guides? | Advisory |
| `rubric-audit` (python) | Does this pass L0–L3? | Pass / Fail |

`code-reviewer` is the only one that reads the work-item packet. On a Python project it defers
code-quality judgement to the other two rather than duplicating it. Never run `review-python` and
`rubric-audit` as though either substitutes for the other — one suggests, one gates.

### Design has two stages, not two options

`architect` (sdlc) produces the issue packet: Story, acceptance criteria, scope boundary, plan.
`architect-feature` (python) consumes an approved packet and produces the blueprint plus the
Layer 3 feature rubric. They run in that order. Neither replaces the other.

### Rubric applicability is python's call

Which rubric layers apply to a project is decided by `python/RULES.md` and the project's own
configuration — not by this file and not by an SDLC role.

## Graceful degradation

A component may be absent. When a skill references content from a component that is not installed,
it says so and continues without that section rather than failing. No skill hard-depends on
another component.

## Version Management

All three components version together. There is no per-component pinning. When a rule changes
materially, record the change with its date and what the previous text claimed.

A consuming project's *brain schema* is a different axis and is not affected by this: it records
which kernel conventions that project's brain data follows, and is governed by `brain/RULES.md`
rule 24.

## Project-level override

A consuming project's `CLAUDE.md` outranks everything here. Record deliberate overrides and why
they exist, per `sdlc/docs/sdlc/mount-contract.md`.

---

**Precedence:** Project > Component > Foundry > Skill default.

**This file's scope:** arbitration between components, and nothing else.
