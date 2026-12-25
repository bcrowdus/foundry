# SDLC Rules

The authoritative ruleset for the SDLC component. The full documents live in
[docs/sdlc/](docs/sdlc/); this file states the rules a skill or agent must not violate, and the
places where Foundry's packaging changes how the SDLC docs read.

Paths below are relative to this file, which sits at this plugin's root — a skill reaches them
directly under the install root. [PRECEDENCE.md](PRECEDENCE.md) says how each runtime names that
root.

A consuming project's own `SDLC-RULES.md`, or its `CLAUDE.md`, may add rules on top of these and may
replace any of them that is not locked. See *The project's file*, after section 5. The steps of each
skill are in [procedures/](procedures/), listed in [PROCEDURES.md](PROCEDURES.md).

## 1. Roles

Five roles, each owning one concern. A role does not perform another role's work.

| Role | Owns | Handoff |
|------|------|---------|
| `story-editor` | The Story's plain language only | Polished Story, or a question for the Architect |
| `architect` | Turning a backlog item into a buildable packet | Issue packet, or a decision request |
| `developer` | Implementing an approved packet | Change, evidence, durable handoff |
| `code-reviewer` | Conformance of the change to its packet | Approval or actionable findings |
| `qa` | Acceptance criteria have evidence | Complete, or return to the stage that can fix it |

Role cards are in [docs/sdlc/agent-roles/](docs/sdlc/agent-roles/). The board stages are in
[agentic-flow.md](docs/sdlc/agentic-flow.md); the stage name `qa` is pinned by
[task-contract.schema.json](docs/sdlc/task-contract.schema.json) and must not be renamed.

## 2. Work-item contract

Every item carries the packet described in [work-items.md](docs/sdlc/work-items.md): Story,
one to four distinct acceptance criteria, out-of-scope boundary, technical plan, verification
approach, and risk classification. Each criterion states how QA can verify it.

An item does not enter Development without a packet. An item does not reach Complete on a
disclaimer.

### Commit only what the work item owns

The Developer inspects `git status` before staging, enumerates the exact paths the item's
implementation touched, stages those by name, and re-reads the staged diff before committing.
Never `git add -A`, `git add .`, or `git commit -a` — a human's unrelated work-in-progress lives in
the same worktree, and a broad stage puts their changes into a commit they never reviewed and
attributes it to the item. Where a file the item owns already carried changes this run did not
write, stop and ask rather than committing them. This mirrors rule 29 of `foundry-brain`'s `RULES.md`; both
components write to the same worktree, so both carry the rule.

## 3. High-risk

[quality-and-risk.md](docs/sdlc/quality-and-risk.md) owns the definition. Two rules govern how
Foundry implements it:

- **There is no separate high-risk-reviewer skill.** Foundry ships one reviewer. High-risk work
  gets the same conformance review at greater depth: checked explicitly against each condition
  that made it High-risk, with no benefit of the doubt extended to an unverified claim.
- **Independence is a property of the context, not the skill.** The Code Review stage requires a
  context outside the one that built the change, and a different model or provider where the
  project can supply one. Invoked inside the building session, `code-reviewer` is a self-check —
  useful, but it does not clear the stage. Say so in the handoff.

Anything needing product judgement, an irreversible action, sensitive access, a new dependency,
or a material security or cost trade-off routes to **Product Owner Review**. Record the action,
its effect, the safeguards, and the exact decision needed, then stop. A decision request is not a
delivery item.

## 4. Knowledge capture

The SDLC does not implement a knowledge base. [knowledge-capture.md](docs/sdlc/knowledge-capture.md)
owns the trust boundary — raw captures are untrusted source material, claims keep their basis,
current is distinguished from historical. Storage, retrieval, and curation belong to the brain component: `brain-dump` to capture,
`query-brain` to read back, `digest-brain` to curate.

Where a digest surfaces a conflict that needs a product decision, raise a Product Owner decision
request per section 3 rather than resolving it in the wiki.

## 5. Skill invocation

- The five role skills are user-invocable and model-invocable. Generated agents receive their role
  skill preloaded and have the `Skill` tool denied, so an agent follows its own role and cannot
  reach for another.
- `re-explain` and `init-tracker` are user-only (`disable-model-invocation: true`) and are never
  preloaded. `init-tracker` writes to a live GitHub project.
- Skills take a single free-form argument string. There are no `--flags`.

## Locked rules

A project's `SDLC-RULES.md`, and its `CLAUDE.md`, may add to these rules with a stricter local rule,
but may never replace them. A `## Changed` entry that names one is refused: the procedure does not
apply it, and says so.

| # | Rule | Why it is locked |
|---|---|---|
| 1 | Commit only what the work item owns | Without it, the Developer can sweep a person's unfinished work into a commit they never reviewed |
| 2 | High-risk | Without it, a project can let an agent take an irreversible action, open sensitive access, or add a dependency with no person deciding, or let the building session clear its own Code Review |

## The project's file

`SDLC-RULES.md` is the project's extension file, as [PRECEDENCE.md](PRECEDENCE.md) describes. It
lives at the project root unless the project's `CLAUDE.md` names another place. The five role
procedures, `create-agent`, `init-foundry` and `foundry-doctor` read this file, then that one.
Its `## Added` section holds local rules, numbered on their own ("Local rule 1"); its `## Changed`
section names each rule here that it replaces, by number or heading, with the reason, who decided,
and when. `init-foundry` offers to write it from [templates/SDLC-RULES.md](templates/SDLC-RULES.md),
and `foundry-doctor` reports an entry that names a missing or a locked rule.

## 6. What Foundry changed

Recorded so the difference from the earlier standalone SDLC version is visible:

| Date | Change |
|------|--------|
| 2026-08-16 | Skills moved from `.claude/skills/` to `skills/` for plugin discovery. |
| 2026-08-16 | `scribe` and `curator` retired; the brain component replaces both. |
| 2026-08-16 | `high-risk-reviewer` skill retired; depth folded into `code-reviewer`. [quality-and-risk.md](docs/sdlc/quality-and-risk.md) still describes the role as a process step, which remains accurate — a cross-vendor reviewer performs it. |
| 2026-08-16 | Codex adapter and `.agents/` runtime assets dropped. |
| 2026-08-16 | Role skills reach SDLC docs through `${CLAUDE_PLUGIN_ROOT}/docs/sdlc/`, falling back to a project's own configured SDLC location where it has one. |
| 2026-08-16 | Correction to the `high-risk-reviewer` row above: [quality-and-risk.md](docs/sdlc/quality-and-risk.md) did **not** read as a process step — it routed High-risk work to that role *"instead of the standard Code Review agent."* Since the developer, code-reviewer, and qa skills all send agents to read that document, they were being pointed at a role that no longer exists. The paragraph now matches section 3 of this file. |
| 2026-08-16 | The five agent templates carry the role card's text inlined, and no `${CLAUDE_PLUGIN_ROOT}` paths: the variable is not expanded inside a project's `.claude/agents/` file, so the previous `@`-import silently imported nothing. Role agents generated before this change ran without their role card. See [MECHANICS.md](MECHANICS.md). |
| 2026-08-16 | Escalation lists in all five templates replaced with the four High-risk conditions from [agentic-flow.md](docs/sdlc/agentic-flow.md). "Architecture violates established patterns" and "Performance SLA at risk" are no longer Product Owner triggers on their own — a pattern departure returns to Architecture & Design. |
| 2026-08-16 | The `developer` role commits on a feature branch and opens a pull request; it never commits to the default branch and never merges. Recorded because the Python component's skills never commit at all, and the two rules were being read as one. |
| 2026-08-23 | The Developer stages by explicit path and never `git add -A`. Recorded because nothing previously required inspecting dirty state first: in a worktree holding a human's uncommitted work, a broad stage committed changes nobody reviewed. Mirrors `brain/RULES.md` rule 29. |
| 2026-11-15 | Each skill's steps moved into [procedures/](procedures/), and each `SKILL.md` became its settings and one line pointing at its procedure. Added *Locked rules* (the commit rule and section 3) and the project's `SDLC-RULES.md`. Previously a project's own rules could only go in its `CLAUDE.md`, and the closing *Precedence* section said "A consuming project's `CLAUDE.md` outranks both", with no exception for a locked rule. Decided by Brinn in Foundry's reorganization, 2026-11-15. |
| 2026-08-16 | `init-tracker` added: applies the [tracker-adapter.md](docs/sdlc/tracker-adapter.md) board mapping to a GitHub Project and records it in the consuming project's `CLAUDE.md`. The `risk` field stays two-valued — `Normal` / `High-risk`. A third "Lite" tier existed before the 2026-08-14 simplification and is **not** being restored: no role branches on it, so it would be a label nothing acts on. |

## Precedence

This file outranks [PRECEDENCE.md](PRECEDENCE.md) on anything within the SDLC's scope. A consuming
project's `SDLC-RULES.md` and `CLAUDE.md` outrank both, except on a locked rule.
