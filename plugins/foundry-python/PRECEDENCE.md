# Foundry Rules and Precedence

Foundry ships as three plugins that install and version separately: `foundry-sdlc`,
`foundry-python`, and `foundry-brain`. Each carries its own numbered ruleset, written
independently of the others. This document does one job: **arbitrate between them.** It does not
restate them, and it does not add rules of its own.

This file is identical in all three plugins, and in the repository's `shared/` directory, which is
the source of truth. A build check asserts the copies are byte-identical. It carries no links,
because a link that resolves from one copy's location would break from another's.

## Precedence Chain (High to Low)

1. **Project-level** — `CLAUDE.md` in the consuming project. Always wins.
2. **Plugin-level** — the `RULES.md` at the root of each plugin. These are the authoritative
   rulesets. Their rules are numbered and skills cite them by number.
3. **Foundry-level** — this file. Applies **only** where two plugins disagree, or where a question
   falls outside every plugin's scope.
4. **Skill-level** — defaults baked into an individual skill.

Foundry-level sits *below* plugin-level deliberately. A plugin ruleset is specific, numbered, and
referenced by running skills; this file is general. A general statement must never override a
specific rule that a skill reads by index.

## Reaching content, and what is out of reach

**Each plugin is its own root.** A skill reaches its own plugin's files from the root of the plugin
that owns it — `RULES.md`, `templates/`, `prompts/`, `guides/` and so on sit directly there, with no
component directory in between.

| Plugin | Contents at its root |
| --- | --- |
| `foundry-brain` | `RULES.md`, `PRECEDENCE.md`, `MECHANICS.md`, `prompts/`, `templates/`, `migrations/`, `skills/` |
| `foundry-python` | `RULES.md`, `PRECEDENCE.md`, `guides/`, `rubrics/`, `templates/`, `agents/`, `skills/` |
| `foundry-sdlc` | `RULES.md`, `PRECEDENCE.md`, `MECHANICS.md`, `docs/sdlc/`, `skills/`, `tools/` |

**A sibling plugin's files are not reachable, and nothing may try.** Each plugin installs as an
isolated copy of its own directory, so a path that climbs out of one plugin to reach another finds
nothing — and finds it silently, which is worse than an error. Anything two plugins both need is
duplicated into both, and a build check keeps the copies honest. The repository root holds
development material only; none of it ships, and no skill may read it.

**How the plugin root is named is the runtime's business, not this file's.** Under Claude Code it is
the variable `CLAUDE_PLUGIN_ROOT`, expanded by the skill loader and resolving to the install
directory of the plugin whose skill is running — a skill runs with the consuming project as its
working directory, so it needs its own root spelled out. The consuming project root is
`CLAUDE_PROJECT_DIR`. Those two are the only variables Claude Code substitutes, and nothing resolves
a `FOUNDRY_*` token. Another runtime binds its own equivalent. Keeping the binding here and the
paths above runtime-neutral is what lets a second runtime consume this precedence chain unchanged;
the repository's `AGENTS.md` says which files may name the variable as a path and which may not.

## Ownership boundaries

Where two plugins could plausibly claim the same work, this is the split. These are the only rules
this file makes.

### Knowledge capture belongs to foundry-brain

`foundry-brain` owns capture, digest, review, and validation of durable knowledge. The SDLC's
`knowledge-capture.md` describes the trust and escalation boundary; it does not describe storage.
A project that wants knowledge capture uses `brain-dump` and `digest-brain`, not a parallel
mechanism.

Reading it back is `query-brain`, which applies rule 19 of `foundry-brain`'s own `RULES.md`: the
wiki is current, an `## Evolution` section is history, `raw/` is provenance rather than an answer,
and a hedged claim keeps its hedge.

### Code review has three distinct entry points

| Skill | Question it answers | Verdict |
|-------|--------------------|---------|
| `code-reviewer` (foundry-sdlc) | Does this change deliver its Architect packet? | Advisory |
| `review-python` (foundry-python) | Is this good Python, per the guides? | Advisory |
| `rubric-audit` (foundry-python) | Does this pass L0–L3? | Pass / Fail |

`code-reviewer` is the only one that reads the work-item packet. On a Python project it defers
code-quality judgement to the other two rather than duplicating it. Never run `review-python` and
`rubric-audit` as though either substitutes for the other — one suggests, one gates.

### Design has two stages, not two options

`architect` (foundry-sdlc) produces the issue packet: Story, acceptance criteria, scope boundary,
plan. `architect-feature` (foundry-python) consumes an approved packet and produces the blueprint
plus the Layer 3 feature rubric. They run in that order. Neither replaces the other.

### Rubric applicability is foundry-python's call

Which rubric layers apply to a project is decided by `foundry-python`'s own `RULES.md` and the
project's own configuration — not by this file and not by an SDLC role.

## Graceful degradation

A plugin may be absent, and with three separate installs that is the normal case rather than the
exception. When a skill references content from a plugin that is not installed, it says so and
continues without that section rather than failing. **No skill hard-depends on another plugin.**

**Detect a sibling by the consuming project's declaration, never by a filesystem path.** A path
test cannot work — a sibling plugin's directory is not visible from inside another plugin — and it
answers the wrong question even when it appears to work, reporting whether a plugin is installed
rather than whether this project uses it. The declarations are:

| To detect | Read the consuming project's `CLAUDE.md` for |
|---|---|
| A brain | a `<brain-root>` declaration, in the `## Brain` block |
| Python standards | a `## Python Standards` block |

A project may have a plugin installed and never have initialized anything with it. The declaration
distinguishes those two states; a path test does not.

## Version Management

**Each plugin versions independently.** They were released together at 2.0.0, when Foundry split
from a single plugin into three, and they diverge from there: a fix to one does not force a release
of the others. Nothing pins a plugin to a particular version of a sibling, because nothing may
depend on a sibling.

When a rule changes materially, record the change with its date and what the previous text claimed,
in the change log of the ruleset that changed.

A consuming project's *brain schema* is a different axis again and is not affected by any of this:
it records which kernel conventions that project's brain **data** follows, and is governed by rule
24 of `foundry-brain`'s own `RULES.md`.

## Project-level override

A consuming project's `CLAUDE.md` outranks everything here. Record deliberate overrides and why
they exist, per the mount contract in `foundry-sdlc`'s `docs/sdlc/mount-contract.md`.

---

**Precedence:** Project > Plugin > Foundry > Skill default.

**This file's scope:** arbitration between plugins, and nothing else.

## Change log

| Date | Change |
|---|---|
| 2026-09-12 | `foundry-brain` rule 36 refined the same day it was written: an absent or empty `**Step order:**` now reads as *not yet assessed* — untrusted, but clearable by the digest — rather than as `reconstructed — unverified`, which only a human can clear. The earlier text said "An absent, empty, or unrecognised value is read as `reconstructed — unverified`", which collapsed two states with different owners: a page someone assessed and found unordered, and a page nobody had looked at. Measured on the first real run: after `upgrade-brain` all 12 slots in `brain-test` were empty and every one was labelled with the form only the human could clear, so the report asked for twelve confirmations where eleven needed only the next digest. `validate-brain` now counts the two states separately and never sums them; `review-brain` reports *not yet assessed* under `maintenance` rather than `needs human decision`. The three forms, the fail-closed default, and rule 36's reasoning are unchanged. |
| 2026-09-12 | `foundry-brain` rule 36 changed mechanism: a `procedure`'s step-order provenance is now a required, closed-vocabulary `**Step order:**` slot with three forms, and absent, empty, or unrecognised is read as `reconstructed — unverified`. Previously rule 36 said only that a reconstructed order "is marked unverified under rule 9 and surfaced by `review-brain`" — it asked for a mark and had no way to notice the mark was missing, so absence was indistinguishable from a confirmed order, a reconstructed-and-unmarked order, and a question nobody had considered. `validate-brain` could flag only the procedures that *were* marked. Measured on two brains built from the same 23 captures: the upgraded one carried the mark on 0 of 14 procedures, the freshly digested one on 8 of 14. Rule 36's reasoning is unchanged; only its mechanism was wrong. Brain schema bumped 4 → 5 with `migrations/4-to-5.md` in the same change. A heuristic inferring reconstruction from a page's cited sources was considered and rejected: six procedures in the second brain legitimately state an order while citing voice transcripts, because the speaker narrated the work while performing it. |
| 2026-09-12 | Foundry split from one plugin into three that install and version separately. Previously this file was `RULES.md` at the repository root, said every component was "one directory below the Foundry install root", and said "All three components version together. There is no per-component pinning." Both claims were true of the single plugin and are false now: each plugin is its own root, a sibling's files are unreachable, and each versions on its own. Sibling detection moved from a filesystem path test to the consuming project's `CLAUDE.md` declaration — the path test cannot work across isolated installs, and tested whether a plugin was installed rather than whether the project used it. |
