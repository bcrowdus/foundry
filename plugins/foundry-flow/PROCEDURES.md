# Procedures — foundry-flow

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill or
an agent that points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-feature-run](procedures/init-feature-run.md) | A project starts using the feature flow: make its `feature-run/` folder, declare it in `CLAUDE.md`, and offer `FLOW-RULES.md`, the *Verifying your work* section and the guardrail hooks. Run again to bring the guardrails copied into the project up to date |
| 2 | [start-feature](procedures/start-feature.md) | A person decides a feature or bug is wanted now: make its run folder and `RUN.md` from a one-line request or a tracker link |
| 3 | [feature-status](procedures/feature-status.md) | Someone asks where the runs stand: each stage's file, and each approval the tier keeps, never counting a file that exists as approved |
| 4 | [capture-intent](procedures/capture-intent.md) | A run has passed Verify and waits at Plan: ask what the request leaves open, one question at a time, and write `intent.md` for the product owner, adding no fact nobody gave |
| 5 | [plan-build](procedures/plan-build.md) | A run has passed Design and waits at Build: write `plan.md` before any code, stop for the plan approval where the tier keeps it, then build test first |
| 6 | [intent-writer](procedures/intent-writer.md) | The agent for the Plan stage: follows `capture-intent`, and does no other stage's work |
| 7 | [developer](procedures/developer.md) | The agent for the Build stage: follows `plan-build`, and does no other stage's work |
| 8 | [re-explain](procedures/re-explain.md) | The person asks, by name, for the last answer again in plainer words. Copied from foundry-sdlc unchanged |

The rules every procedure follows are in [RULES.md](RULES.md).
