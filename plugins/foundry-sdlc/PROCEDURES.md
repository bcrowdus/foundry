# Procedures — foundry-sdlc

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill that
points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-foundry](procedures/init-foundry.md) | A project adopts Foundry for the first time: choose the roles, generate their agents, and set up Python standards and a brain where those plugins are in use |
| 2 | [create-agent](procedures/create-agent.md) | A project needs an agent for one role, or an existing one regenerated, from the role templates |
| 3 | [architect](procedures/architect.md) | A backlog item needs investigating and planning: write its packet — Story, acceptance criteria, scope, and plan — before any development |
| 4 | [story-editor](procedures/story-editor.md) | A packet is written and its Story must read plainly for a Product Owner, with scope, criteria, and design left unchanged |
| 5 | [developer](procedures/developer.md) | An approved packet is ready to build: implement it, run the checks, and hand it to Code Review |
| 6 | [code-reviewer](procedures/code-reviewer.md) | A change must be checked against its packet; in the building session this is a self-check, not the Code Review stage |
| 7 | [qa](procedures/qa.md) | A reviewed item must be verified against its acceptance criteria before it moves to Complete |
| 8 | [init-tracker](procedures/init-tracker.md) | The person asks to set up or check a GitHub Projects board against the SDLC stages; it writes to a live board, so only on request |
| 9 | [foundry-doctor](procedures/foundry-doctor.md) | A project's Foundry setup needs a read-only health check, for example after an upgrade |
| 10 | [re-explain](procedures/re-explain.md) | The person asks for the previous answer again in plain words; only on request |

The rules every procedure follows are in [RULES.md](RULES.md), and a project's own rules on top of
them are in its `SDLC-RULES.md`.
