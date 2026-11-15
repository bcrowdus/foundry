# Plan — reorganize Foundry before the next plugin

**Status:** draft for review. Written 2026-11-15. Nothing here is built.
**Scope:** four changes that apply to every plugin, made while no project uses Foundry, so nothing
breaks. They come before `foundry-flow` ([ai-native-sdlc.md](ai-native-sdlc.md)), which is built on
them.
**How it is built:** a staged run in [reorganization-run/](reorganization-run/AGENTS.md), one stage
per session, each reviewed by a second session and by Brinn before the next starts, one pull
request at the end.

---

## Why now

Three things came together on 2026-11-14 and 2026-11-15:

1. A new plugin, `foundry-productivity`, takes the writing tools and session handoff that are not
   about any one plugin.
2. A project should be able to **extend** a plugin's rules from a file of its own, not only by
   writing a section into its `CLAUDE.md`.
3. Every skill's steps should live in a file that any agent tool can read. Today the plugins have 27
   skill and agent files, and only `digest-brain` sends its main work to a portable file
   (`prompts/digest.md`). The rest hold their steps themselves, so the steps only run under Claude
   Code.

All three change how every plugin is laid out. Doing them one plugin at a time would leave two
layouts side by side; doing them before `foundry-flow` means the new plugin starts in the final
layout.

---

## Change 1 — procedures live outside the skills

The idea comes from `dts7x-tooling`, where every skill and agent file holds only its settings and
one line pointing at `_shared/procedures/<name>.md`, and a test checks that the pointer holds no
steps. Brinn's reason: the procedures stay usable if the agent tool changes.

- **Each plugin gets a `procedures/` folder** in the portable tier (`AGENTS.md`, the tier table).
  One file per procedure, no `${CLAUDE_PLUGIN_ROOT}` paths.
- **Each `SKILL.md` and agent file becomes a pointer:** its frontmatter (name, description, tools,
  model), then one line, "Follow `procedures/<name>.md` exactly." The frontmatter is the only part
  that belongs to Claude Code.
- **A procedure names the action, never the tool.** "Start a reviewer in a fresh context", not the
  name of a Claude Code tool or slash command. The adapter says which tool does it. dts7x leaks in
  a few places (its `05_test` stage names `/code-review medium`); Foundry avoids that from the
  start.
- **Each plugin gets a `PROCEDURES.md` index**: every procedure, one line on when to use it. Claude
  Code finds a skill from its `description`; another tool has no such thing, so without an index
  the procedures are portable but cannot be found.
- **`validate_repo.py` checks** that an adapter file holds no steps beyond its pointer, and that
  every pointer names a procedure that exists.

## Change 2 — a project extends a plugin with a file of its own

Today a project's own rules can only go in a section of its `CLAUDE.md` — for the brain, the "Local
rules on top of the kernel" section of `templates/consuming-CLAUDE.md`. That works for two lines and
mixes rules into a file with other jobs.

**The extension file.** Each plugin reads one file the project owns, named for what it extends:

| Plugin | File | Default location |
|---|---|---|
| foundry-brain | `BRAIN-RULES.md` | `<brain-root>/` |
| foundry-python | `PYTHON-RULES.md` | project root |
| foundry-sdlc | `SDLC-RULES.md` | project root |
| foundry-productivity | `WRITING-RULES.md` | project root |
| foundry-flow (later) | `FLOW-RULES.md` | `feature-run/` |

The location is declared in the project's `CLAUDE.md`, with the default above. Every procedure reads
the plugin's own rules, then the extension file, and the extension file wins where they conflict.

**Its shape.** Two sections, so a reader sees at once what was added and what was replaced:

```markdown
# Brain rules — added to foundry-brain's RULES.md

## Added
- Local rule 1: Never capture a customer's name; write {Customer}.

## Changed
- Replaces plugin rule 14: procedures go stale after 6 months, not 12.
  Why: our runbooks change every release. (Brinn, 2026-11-15)
```

Local rules are numbered on their own ("Local rule 1"), so a plugin can renumber its rules without
breaking a project. A changed rule names the rule it replaces and why — `shared/PRECEDENCE.md`
already asks a project to record each deliberate override and its reason.

**Locked rules** (agreed 2026-11-15). Each plugin marks a small set of its rules **locked**: an
extension file may add to a locked rule but never replace it. Safety rules are the reason —
without a lock, `FLOW-RULES.md` could switch off "credentials never enter the diff". The validator
refuses an extension file whose `## Changed` names a locked rule, and each plugin's validate
procedure (`validate-brain` today) checks the project's file the same way.

**A project copy replaces the plugin's copy.** A template, a page kind, or the humanizer's pattern
list that the project keeps its own copy of is used instead of the plugin's. `create-agent` already
works this way for agents.

## Change 3 — shared documents are copied, never reached

`shared/PRECEDENCE.md` is the model: one source in `shared/`, a byte-identical copy in each plugin,
and `validate_repo.py` refuses a copy that differs. Today that check handles one file. It becomes a
table — each shared file and the plugins that carry it:

| Source in `shared/` | Copied into |
|---|---|
| `PRECEDENCE.md` | every plugin |
| `plain-language.md` (moved from `foundry-sdlc/docs/sdlc/`) | productivity, sdlc, flow |
| `writing-rules.md` (new; from dts7x's rules 5–29, made general) | productivity, sdlc, flow |
| `humanizer.md` (new; Humanizer v3.1.0, MIT licence, notice kept) | productivity, sdlc, flow |

This is the fallback: a plugin always has its own copy, so nothing depends on a sibling being
installed, and the project's extension file (`WRITING-RULES.md`) is a project file every plugin can
read. A procedure reads the project's file first, then its own copy.

## Change 4 — foundry-productivity

A new plugin for the tools that serve every project, whatever else it uses.

| Kind | Name | Job |
|---|---|---|
| Skill | `humanize` | Rewrite text so it does not read as machine-written, keeping what it says. From dts7x's `tooling-humanizer` |
| Skill | `write-for-reader` | The writer-and-checker pair from dts7x's `tooling-digest-summary`: a fresh writer drafts, a lint script catches what a script can see, a cold checker that reads only the text lists Must fix and Could fix, one fix round |
| Agent | `plain-checker` | The cold checker. Read only; edits nothing |
| Skill | `session-handoff` | Write what is in flight to a handoff file before `/clear`. From dts7x's procedure |
| Hook | `session_handoff_hook.py` | On the first prompt after `/clear`, hand the new context its file. Standard-library Python |
| Skill | `init-writing` | Write the project's `CLAUDE.md` declaration and, if wanted, `WRITING-RULES.md` and a `GLOSSARY.md` |
| Tool | `tools/lint_text.py` | The script half of the checker: long sentences, unexplained codes, words from the plain-word table. Rewritten from dts7x's `lint_summary.py`, which imports the `dts7x` package, to the standard library |
| Template | `GLOSSARY.md` | One plain meaning per term |

The plain-language standard moves here as its home (decided 2026-11-15); `AGENTS.md` keeps saying it
binds every document in this repository.

---

## The other gaps, settled into the stages

Each was raised on 2026-11-15 and agreed to be part of this plan.

| Gap | Where it is handled |
|---|---|
| Rules a project must not override | Change 2, locked rules |
| Another tool cannot find the procedures | Change 1, `PROCEDURES.md` |
| Hooks run only in Claude Code | Each hook is a standard-library script with a thin entry point for each place it runs: a Claude Code hook, a git hook, a CI step. dts7x's tracked `.githooks/` is the model. Applies to the productivity hook here and every `foundry-flow` hook later |
| Nothing proves the move kept each skill's behaviour | Stage 02 writes a few eval cases per plugin (`claude plugin eval`, which reads each plugin's `evals/` folder) and records results before anything moves; each plugin's stage runs them again after |
| `shared/PRECEDENCE.md` names three plugins and has no extension files | Stage 01 adds extension files and locked rules; stage 07 lists the plugins as they are at release |
| No declaration or setup step for a new plugin | `init-writing` in Change 4; `foundry-flow` gets its own |

---

## The stages

| # | Stage | One job |
|---|---|---|
| 01 | `foundation` | The repository rules: `procedures/` in the portable tier, extension files and locked rules in `PRECEDENCE.md`, the shared-copy table and the adapter check in `validate_repo.py` |
| 02 | `baseline` | Eval cases for brain, python and sdlc, run before anything moves; results recorded |
| 03 | `productivity` | The new plugin, built in the final layout from the start |
| 04 | `brain` | Procedures out of the 10 skills, `BRAIN-RULES.md`, locked rules, `PROCEDURES.md`; evals again |
| 05 | `python` | The same for 6 skills and `python-auditor`; `PYTHON-RULES.md` |
| 06 | `sdlc` | The same for 10 skills; `SDLC-RULES.md`; `story-editor` uses the shared writing copies |
| 07 | `release` | `PRECEDENCE.md`, `FOUNDRY.md`, `README.md`, the marketplace, version numbers, both gates, the pull request |

Each stage's contract is in `reorganization-run/stages/`. The order matters: 01 sets the rules
every later stage is checked against; 02 must run before 04–06 change anything; 03 comes before 06
because `story-editor` needs the writing copies 03 creates.

**After this run:** `foundry-flow` is its own run and its own pull request, staged the same way,
from [ai-native-sdlc.md](ai-native-sdlc.md)'s build order.

---

## Open questions

1. **Committing before review.** Settled 2026-11-15: the run commits each stage before review and
   pushes only after Brinn approves, for this run only (Brinn). See
   [reorganization-run/AGENTS.md](reorganization-run/AGENTS.md), *Commits*.
2. **Brain schema.** Moving local rules from `CLAUDE.md` into `BRAIN-RULES.md` changes where a
   brain's conventions live. Whether that is a schema change under `foundry-brain` rule 24 (which
   says an upgrade is structural) is settled in stage 04, with a migration if it is.
3. **Version numbers.** Every existing plugin changes layout, so each takes a major version:
   brain 4.1.0 → 5.0.0, python 2.1.1 → 3.0.0, sdlc 2.0.0 → 3.0.0; productivity starts at 1.0.0.
   Settled in stage 07.
