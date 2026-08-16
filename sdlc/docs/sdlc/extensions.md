# Extensions

These documents support real needs beyond the lean agentic flow. None is required to run the core board or agent handoffs.

| Extension | Use it when |
|---|---|
| [tracker-adapter.md](tracker-adapter.md) | A project needs a concrete tracker or GitHub Projects mapping. |
| [task-contract.md](task-contract.md) and [task-contract.schema.json](task-contract.schema.json) | An orchestrator or dashboard must read work state programmatically. |
| [knowledge-capture.md](knowledge-capture.md) | The project maintains durable knowledge beyond individual issues. |
| [mount-contract.md](mount-contract.md) | The project composes this repository with other shared repositories. |
| [Codex adapter](../adapters/codex.md) and Codex runtime assets (`.agents/skills/`) | The project uses Codex for role-based work or wants one on-demand SDLC orchestration skill. |
| Claude runtime assets (`.claude/skills/` and `.claude/agents/`) | The project uses Claude Code and wants executable forms of the Architect, Developer, QA, review, and optional knowledge-capture roles. |

An extension may add its own implementation detail, but it must not add a core board stage or make the Product Owner a routine approval gate.
