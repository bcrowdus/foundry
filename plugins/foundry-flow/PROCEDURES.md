# Procedures — foundry-flow

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill that
points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-flow](procedures/init-flow.md) | A project adopts the change pipeline, or updates its copy |
| 2 | [start-drop](procedures/start-drop.md) | Something is to be changed or fixed: open a drop and settle its intent |
| 3 | [work-drop](procedures/work-drop.md) | A drop is ready for its next stage, or the person asks where the drops stand |
| 4 | [playbook-audit](procedures/playbook-audit.md) | The person asks for an audit of a drop's documents before Build; only on request |

The rules every procedure follows are in [RULES.md](RULES.md), and a project's own rules on top of
them are in its `pipelines/flow/FLOW-RULES.md`.
