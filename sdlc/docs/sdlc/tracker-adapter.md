# Tracker adapter

**Optional.** The core SDLC is tracker-agnostic. This document maps its visible handoffs to any Kanban-style tracker; GitHub Projects is one possible implementation.

## Keep the tracker as a view

The issue is the working record. It holds the Story, acceptance criteria, scope, technical plan, decisions, and links to evidence. Pull requests, CI, and deployment systems keep their own native records. The board only shows where work is and who owns the next handoff.

Do not create fields for every line in the issue template. Do not make a status transition substitute for evidence or a required Product Owner decision.

## Board mapping

| Board stage | Meaning |
|---|---|
| **Backlog** | Captured idea; not yet designed. |
| **Architecture & Design** | The Architect is producing or revising the issue packet. |
| **Development** | The Development agent is implementing and self-checking the work. |
| **Code Review** | A fresh-context reviewer is checking the change. |
| **QA** | The QA agent is verifying the acceptance criteria and collecting evidence. |
| **Product Owner Review** | High-risk work is paused for a specific decision. |
| **Complete** | The completion conditions in `quality-and-risk.md` are met. |

Use a single optional **Risk** field with `Normal` and `High-risk`. It identifies items with a High-risk action or unresolved decision, rather than products in a sensitive domain; it does not replace the issue's risk explanation.

## GitHub Projects example

Create one single-select field named **Stage** with the values above. Optionally add **Risk**. Use the Stage field for the board columns and the issue body for all rich content.

Use the included [Work item Issue Form](${CLAUDE_PLUGIN_ROOT}/.github/ISSUE_TEMPLATE/work-item.yml) to collect a title, a short problem statement, and optional context. The Architect fills the rest of the packet. Keep this single intake template for features, bugs, chores, and research until a real group of submitters repeatedly needs different questions. Avoid automations that mark an item Complete merely because a pull request merged; QA must confirm what actually happened first.

## Local file tracking

A project without a hosted tracker can store the contract directly, one file per item:

```text
.sdlc/tasks/<id>.json
```

Validate each file against [task-contract.schema.json](task-contract.schema.json). Git history is the audit trail; there is no separate board state to keep in sync.

## When to use the machine contract

Most projects should not. If an orchestrator or dashboard must read and act on task state, use the advanced [task contract](task-contract.md). It serializes this same flow; it is not a second tracker or a mandatory system of record.
