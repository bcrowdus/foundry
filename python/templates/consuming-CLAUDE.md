# Consuming-project CLAUDE.md template

Copy the block below into the `CLAUDE.md` of any project that uses the `python-pattern-practices`
plugin, and fill in the bracketed values. Every skill reads this block to learn which rubric layers
are in force and how to run the gate. Without it, the skills have to guess.

[`init-standards`](../skills/init-standards/SKILL.md) writes this block for you.

```markdown
## Python Standards

This project uses the `python-pattern-practices` plugin. Its ruleset is authoritative except where
this file explicitly overrides a rule.

### Rubric layers in force

*Declared, not discovered — a rubric file that is not listed here is not graded.*

| Layer | Source | Path |
|---|---|---|
| L0 universal | plugin | — |
| L1 python-fastapi | plugin | — |
| L2 [integration name] | project | `rubrics/L2-[slug].md` |
| L3 feature rubrics | project | `rubrics/L3/` |

### Gate

*Commands the audit reads instead of judging `verify: gate` items by eye. Each must exit non-zero
on failure and print machine-readable output.*

| Check | Command |
|---|---|
| Lint | `[ruff check .]` |
| Types | `[pyright]` |
| Tests | `[pytest -q]` |
| Coverage | `[pytest --cov=src --cov-report=term-missing --cov-fail-under=80]` |

- **Coverage floor:** [80] — governs L1-14
- **Source root:** [`src/`]
- **Test root:** [`tests/`]

### Overrides

*Each row suspends or changes a framework rule for this project. State the reason — an override with
no reason attached gets re-litigated in three weeks. Delete the rows if there are none.*

| Rule | Change | Reason |
|---|---|---|
| [L1-14] | [Floor lowered to 60% until the parser suite lands] | [Legacy module has no seams yet] |

### Domain context

*What an architect or auditor cannot infer from the code. Two or three lines. Delete if the code
speaks for itself.*

- [e.g. "Invoice totals are authoritative from the PDF, never recomputed from line items."]
```

## Notes

- Only the **Rubric layers** and **Gate** sections are strictly required. The rest sharpen the
  skills' judgment.
- Do **not** restate framework rules here — the plugin already carries them, and a stale copy is
  worse than no copy. Reference them by ID.
- L2 and L3 rubrics belong to the project, not the plugin. See
  [../rubrics/README.md](../rubrics/README.md) for when an L2 rubric earns its own shared plugin
  instead.
