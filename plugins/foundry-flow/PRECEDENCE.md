# Foundry Rules and Precedence

Foundry ships as five plugins that install and version separately: `foundry-sdlc`,
`foundry-python`, `foundry-brain`, `foundry-productivity`, and `foundry-flow`. Each carries its own numbered ruleset, written
independently of the others. This document does one job: **arbitrate between them.** It does not
restate them, and it does not add rules of its own.

This file is identical in all five plugins, and in the repository's `shared/` directory, which is
the source of truth. A build check asserts the copies are byte-identical. It carries no links,
because a link that resolves from one copy's location would break from another's.

## Precedence Chain (High to Low)

1. **Project-level** — `CLAUDE.md` in the consuming project, and the project's extension file for
   each plugin it uses (see *Extending a plugin from the project*). Wins over everything below,
   except that a locked rule cannot be replaced.
2. **Plugin-level** — the `RULES.md` at the root of each plugin. These are the authoritative
   rulesets. Their rules are numbered and skills cite them by number.
3. **Foundry-level** — this file. Applies **only** where two plugins disagree, or where a question
   falls outside every plugin's scope.
4. **Skill-level** — defaults baked into an individual skill.

Foundry-level sits *below* plugin-level deliberately. A plugin ruleset is specific, numbered, and
referenced by running skills; this file is general. A general statement must never override a
specific rule that a skill reads by index.

## Extending a plugin from the project

A project adds to a plugin's rules, or replaces one of them, in a file of its own rather than in a
section of its `CLAUDE.md`. Each plugin reads one such file, the **extension file**, named
`<NAME>-RULES.md` for the plugin it extends:

| Plugin | Extension file | Default location |
| --- | --- | --- |
| `foundry-brain` | `BRAIN-RULES.md` | the brain root |
| `foundry-python` | `PYTHON-RULES.md` | the project root |
| `foundry-sdlc` | `SDLC-RULES.md` | the project root |
| `foundry-productivity` | `WRITING-RULES.md` | the project root |
| `foundry-flow` | `FLOW-RULES.md` | the project's `feature-run/` folder |

The project's `CLAUDE.md` declares where the file is; without a declaration the default above
applies. The project owns the file, so it outlives a plugin upgrade. `WRITING-RULES.md` is the one
file more than one plugin reads: `foundry-sdlc`'s `story-editor` reads it too, before its own copies
of the writing rules.

**Every procedure reads the plugin's own `RULES.md`, then the extension file.** Where the two
conflict, the extension file wins, unless the rule is locked.

**The file has two sections**, so a reader sees at once what was added and what was replaced:

- `## Added` — rules the plugin does not have. They are numbered on their own, "Local rule 1",
  "Local rule 2", never with the plugin's numbers, so a plugin can renumber its rules without
  breaking a project.
- `## Changed` — each entry names the plugin rule it replaces by number, says what replaces it, and
  says why, with who decided and when. A replacement with no reason is a defect: the reason is what
  lets the next person decide whether it still holds.

**Locked rules.** Each plugin marks a small set of its own rules as locked — the rules that keep a
project safe, such as one that keeps credentials out of a commit. They are listed in one place: a
`## Locked rules` section in the plugin's `RULES.md`, holding a table with one row per rule, which
names the rule by its number or heading and says why it is locked. An extension
file may add to a locked rule, with a local rule that makes it stricter, but may never replace it.
A `## Changed` entry that names a locked rule is refused: the plugin's validator rejects the file,
and a procedure that meets one does not apply it and says so. The same holds for the project's
`CLAUDE.md`: being project-level does not unlock a locked rule.

**A project copy of a template replaces the plugin's.** Where a project keeps its own copy of a
template, a page kind, or a list the plugin ships, the plugin uses the project's copy instead of
its own, in full — the two are not merged.

## Reaching content, and what is out of reach

**Each plugin is its own root.** A skill reaches its own plugin's files from the root of the plugin
that owns it — `RULES.md`, `templates/`, `prompts/`, `guides/` and so on sit directly there, with no
component directory in between.

**A skill's steps live in a procedure.** Each plugin keeps one file per procedure in `procedures/`,
and lists them in `PROCEDURES.md` with one line on when to use each, so a runtime with no skill
loader can still find them. A skill or agent file holds its settings and one line pointing at its
procedure.

| Plugin | Contents at its root |
| --- | --- |
| `foundry-brain` | `RULES.md`, `PRECEDENCE.md`, `PROCEDURES.md`, `MECHANICS.md`, `procedures/`, `prompts/`, `templates/`, `migrations/`, `skills/` |
| `foundry-python` | `RULES.md`, `PRECEDENCE.md`, `PROCEDURES.md`, `FRAMEWORK.md`, `DELIVERY.md`, `procedures/`, `guides/`, `rubrics/`, `templates/`, `agents/`, `skills/` |
| `foundry-sdlc` | `RULES.md`, `PRECEDENCE.md`, `PROCEDURES.md`, `MECHANICS.md`, `plain-language.md`, `writing-rules.md`, `humanizer.md`, `procedures/`, `docs/sdlc/`, `templates/`, `skills/`, `tools/` |
| `foundry-productivity` | `RULES.md`, `PRECEDENCE.md`, `PROCEDURES.md`, `plain-language.md`, `writing-rules.md`, `humanizer.md`, `procedures/`, `templates/`, `agents/`, `skills/`, `hooks/`, `tools/` |
| `foundry-flow` | `RULES.md`, `PRECEDENCE.md`, `PROCEDURES.md`, `plain-language.md`, `docs/`, `templates/` |

`PRECEDENCE.md`, `plain-language.md`, `writing-rules.md` and `humanizer.md` are shared documents:
one source in the repository, and a byte-identical copy in each plugin that needs it.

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

### Writing tools and session handoff belong to foundry-productivity

`foundry-productivity` owns the tools for how text reads: `humanize`, `write-for-reader` with its
`plain-checker` and lint script, and `init-writing`, which declares the project's writing rules. It
is the home of the plain-language standard, the writing rules and the humanizer's patterns. It also
owns session handoff: the `session-handoff` procedure and the hook that hands a fresh context its
file. Another plugin that needs the writing rules, such as `foundry-sdlc`'s `story-editor`, reads
its own copy of them and the project's `WRITING-RULES.md`; it does not build a second set of
writing tools. `foundry-flow` declares `foundry-productivity` as a dependency instead (see
*Graceful degradation*) and runs that plugin's writer and checker.

### foundry-sdlc and foundry-flow are alternatives

Both carry a project's work from a request to a finished change, in different shapes:
`foundry-sdlc` hands an issue from role to role, and `foundry-flow` moves a feature through its
stages by committed stage files. **A project uses one of the two, never both.** Their stages, their
approvals and their records do not map onto each other, so running both would give one piece of
work two sets of gates. A project chooses by which one it initializes; neither reads the other's
files or rules.

## Graceful degradation

A plugin may be absent, and with five separate installs that is the normal case rather than the
exception. When a skill references content from a plugin that is not installed, it says so and
continues without that section rather than failing. **No skill hard-depends on another plugin**,
with one exception: a plugin may require another by declaring it under `dependencies` in its
`plugin.json`, so the installer installs the two together and keeps the dependent plugin disabled
while the other is missing. A dependency that is not declared there does not exist. The one
declared dependency is `foundry-flow` on `foundry-productivity`. Even then, the dependent plugin
calls the other's skills and agents by name; it never reads the other's files.

**Detect a sibling by the consuming project's declaration, never by a filesystem path.** A path
test cannot work — a sibling plugin's directory is not visible from inside another plugin — and it
answers the wrong question even when it appears to work, reporting whether a plugin is installed
rather than whether this project uses it. The declarations are:

| To detect | Read the consuming project's `CLAUDE.md` for |
|---|---|
| A brain | a `<brain-root>` declaration, in the `## Brain` block |
| Python standards | a `## Python Standards` block |
| Writing rules | a `## Writing` block |
| The feature flow | a `## Feature Flow` block |

A project may have a plugin installed and never have initialized anything with it. The declaration
distinguishes those two states; a path test does not.

## Version Management

**Each plugin versions independently.** They were released together at 2.0.0, when Foundry split
from a single plugin into three, and they diverge from there: a fix to one does not force a release
of the others. `foundry-productivity` joined in Foundry's reorganization of 2026-11-15, at 1.0.0. Nothing pins a plugin to a particular version of a sibling: the one declared
dependency (see *Graceful degradation*) names the plugin and no version.

When a rule changes materially, record the change with its date and what the previous text claimed,
in the change log of the ruleset that changed.

A consuming project's *brain schema* is a different axis again and is not affected by any of this:
it records which kernel conventions that project's brain **data** follows, and is governed by rule
24 of `foundry-brain`'s own `RULES.md`.

## Project-level override

A consuming project's `CLAUDE.md` and its extension files outrank everything here, except a locked
rule. Record deliberate overrides and why they exist: in the extension file's `## Changed` section
for a plugin rule, and per the mount contract in `foundry-sdlc`'s `docs/sdlc/mount-contract.md` for
anything else.

---

**Precedence:** Project > Plugin > Foundry > Skill default. A locked rule cannot be replaced from
the project level.

**This file's scope:** arbitration between plugins, and nothing else.

## Change log

| Date | Change |
|---|---|
| 2026-11-15 | Added `foundry-flow`: to the plugin list, the extension-file table (`FLOW-RULES.md`, in `feature-run/`), the contents table, the detection table (a `## Feature Flow` block), and an ownership boundary saying `foundry-sdlc` and `foundry-flow` are alternatives a project chooses between, never both. Allowed a plugin to require another by declaring it under `dependencies` in its `plugin.json`, and recorded the one such dependency, `foundry-flow` on `foundry-productivity`. Previously this file said "Foundry ships as four plugins", "four separate installs", "No skill hard-depends on another plugin" with no exception, and "nothing may depend on a sibling". Decided by Brinn, 2026-11-15, in stage 01 of the foundry-flow run: he preferred the dependency to foundry-flow carrying its own copies of the writing rules and the humanizer. |
| 2026-11-15 | Listed the four plugins as they are after Foundry's reorganization. Added `foundry-productivity`: to the plugin list, the extension-file table (`WRITING-RULES.md`), the contents table, an ownership boundary for writing tools and session handoff, and the detection table (a `## Writing` block). The contents table now lists `procedures/` and `PROCEDURES.md` in every plugin, and the shared writing copies where they are carried. Previously this file said Foundry "ships as three plugins", "identical in all three plugins" and "three separate installs", and its tables named only brain, python and sdlc, with no `procedures/`. |
| 2026-11-15 | Added the extension file to the project level: a project extends a plugin's rules in its own `<NAME>-RULES.md`, with `## Added` (local rules, numbered on their own) and `## Changed` (a replaced plugin rule, by number, with the reason), and a project copy of a template replaces the plugin's. Added locked rules, which a project may add to but never replace. Previously the project level was only `CLAUDE.md`, described as "Always wins", and the summary line read "Project > Plugin > Foundry > Skill default." with no exception. "Always wins" let a project switch off a safety rule; the extension file and the lock come from Foundry's reorganization plan of 2026-11-15. |
| 2026-11-15 | `foundry-flow`'s ownership boundary said it "moves a feature through six stages"; it now says "through its stages", since foundry-flow added a Verify stage before Plan (Brinn, 2026-11-15, in the flow run's stage 02). |
| 2026-09-12 | `foundry-brain` rule 36 refined the same day it was written: an absent or empty `**Step order:**` now reads as *not yet assessed* — untrusted, but clearable by the digest — rather than as `reconstructed — unverified`, which only a human can clear. The earlier text said "An absent, empty, or unrecognised value is read as `reconstructed — unverified`", which collapsed two states with different owners: a page someone assessed and found unordered, and a page nobody had looked at. Measured on the first real run: after `upgrade-brain` all 12 slots in `brain-test` were empty and every one was labelled with the form only the human could clear, so the report asked for twelve confirmations where eleven needed only the next digest. `validate-brain` now counts the two states separately and never sums them; `review-brain` reports *not yet assessed* under `maintenance` rather than `needs human decision`. The three forms, the fail-closed default, and rule 36's reasoning are unchanged. |
| 2026-09-12 | `foundry-brain` rule 36 changed mechanism: a `procedure`'s step-order provenance is now a required, closed-vocabulary `**Step order:**` slot with three forms, and absent, empty, or unrecognised is read as `reconstructed — unverified`. Previously rule 36 said only that a reconstructed order "is marked unverified under rule 9 and surfaced by `review-brain`" — it asked for a mark and had no way to notice the mark was missing, so absence was indistinguishable from a confirmed order, a reconstructed-and-unmarked order, and a question nobody had considered. `validate-brain` could flag only the procedures that *were* marked. Measured on two brains built from the same 23 captures: the upgraded one carried the mark on 0 of 14 procedures, the freshly digested one on 8 of 14. Rule 36's reasoning is unchanged; only its mechanism was wrong. Brain schema bumped 4 → 5 with `migrations/4-to-5.md` in the same change. A heuristic inferring reconstruction from a page's cited sources was considered and rejected: six procedures in the second brain legitimately state an order while citing voice transcripts, because the speaker narrated the work while performing it. |
| 2026-09-12 | Foundry split from one plugin into three that install and version separately. Previously this file was `RULES.md` at the repository root, said every component was "one directory below the Foundry install root", and said "All three components version together. There is no per-component pinning." Both claims were true of the single plugin and are false now: each plugin is its own root, a sibling's files are unreachable, and each versions on its own. Sibling detection moved from a filesystem path test to the consuming project's `CLAUDE.md` declaration — the path test cannot work across isolated installs, and tested whether a plugin was installed rather than whether the project used it. |
