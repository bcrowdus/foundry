# Procedures — foundry-python

Every procedure this plugin ships, with when to use it. Each file in `procedures/` holds the whole
of one procedure, and any agent tool can follow it. Under Claude Code each one also has a skill or
an agent that points at it.

| # | Procedure | Use it when |
|:-:|:--|:--|
| 1 | [init-standards](procedures/init-standards.md) | A project adopts the Python standards for the first time: write the `## Python Standards` block in `CLAUDE.md`, copy the ruff, pyright and pytest gate settings into the project, and create `rubrics/` |
| 2 | [architect-feature](procedures/architect-feature.md) | A feature is about to be built: write its design and a Layer 3 rubric naming the tests it must have, before any code |
| 3 | [rubric-audit](procedures/rubric-audit.md) | Code must be graded Pass or Fail against the rubric layers in force, before a merge |
| 4 | [rubric-remediate](procedures/rubric-remediate.md) | An audit reported failures: fix them, then re-grade only those items |
| 5 | [promote-finding](procedures/promote-finding.md) | A finding no rubric item covers has turned up a second time: write it into the project's Layer 2 rubric |
| 6 | [review-python](procedures/review-python.md) | The person wants feedback on Python code: suggestions with before and after code, never a Pass or Fail |
| 7 | [python-auditor](procedures/python-auditor.md) | An unattended job runs the whole cycle — design, audit, fix, promote — choosing which of the procedures above each request needs |

The rules every procedure follows are in [RULES.md](RULES.md), and a project's own rules on top of
them are in its `PYTHON-RULES.md`.
