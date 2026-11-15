# Procedures — foundry-flow

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill or
an agent that points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-feature-run](procedures/init-feature-run.md) | A project starts using the feature flow: make its `feature-run/` folder, declare it in `CLAUDE.md`, and offer `FLOW-RULES.md` and the *Verifying your work* section |
| 2 | [start-feature](procedures/start-feature.md) | A person decides a feature or bug is wanted now: make its run folder and `RUN.md` from a one-line request or a tracker link |
| 3 | [feature-status](procedures/feature-status.md) | Someone asks where the runs stand: each stage's file, and each approval the tier keeps, never counting a file that exists as approved |

The rules every procedure follows are in [RULES.md](RULES.md).
