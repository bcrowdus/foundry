# Consuming-project CLAUDE.md template

Copy the block below into the `CLAUDE.md` of any project that uses Foundry's python component,
and fill in the bracketed values. Every skill reads this block to learn which rubric layers
are in force and how to run the gate. Without it, the skills have to guess.

[`init-standards`](../skills/init-standards/SKILL.md) writes this block for you.

```markdown
## Python Standards

This project uses the `foundry` plugin's Python standards. That ruleset is authoritative except
where this file explicitly overrides a rule.

### Rubric layers in force

*Declared, not discovered — a rubric file that is not listed here is not graded.*

| Layer | Source | Path |
|---|---|---|
| L0 universal | plugin | — |
| L1 python-fastapi | plugin | — |
| L2 [integration name] | project | `rubrics/L2-[slug].md` |
| L3 feature rubrics | project | `rubrics/L3/` |

### Audit scopes

*Which layers apply to which paths. A stack rubric written for one kind of code produces false
failures when applied to another — L1 requires async database, HTTP, queue, and file I/O, which
ordinary Streamlit code does not do. Declare the boundary instead of arguing it every audit.*

| Scope | Paths | Layers in force | Exceptions |
|---|---|---|---|
| [API] | [`src/api/`, `src/services/`] | [L0, L1, L2, L3] | [none] |
| [UI] | [`src/ui/`] | [L0, L3] | [L1-05, L1-25 — synchronous by design; the UI calls the API over HTTP and never touches the database] |

- Every exception names the item **and the concrete reason**. "Streamlit is synchronous" is a
  reason; "does not apply" is not.
- A path in no scope is **not audited**. Say so in the audit rather than grading it by default.

### Gate

*Commands the audit reads instead of judging `verify: gate` items by eye. Each must exit non-zero
on failure and print machine-readable output.*

| Check | Command |
|---|---|
| Lint | `[ruff check .]` |
| Format | `[ruff format --check src tests]` |
| Types | `[pyright]` |
| Tests | `[pytest -q]` |
| Coverage | `[pytest --cov=src --cov-report=term-missing --cov-fail-under=80]` |
| Lockfile | `[git ls-files --error-unmatch uv.lock]` |

- **Coverage floor:** [80] — governs L1-14
- **Lockfile check:** governs L0-11 and L1-19. It asserts the lockfile is *tracked*, not merely
  present — an untracked lockfile satisfies neither item. Name your own file (`uv.lock`,
  `poetry.lock`); the command is the project's, the obligation is the framework's. **L1-31 requires
  a lockfile tool**, so a hand-maintained `requirements.txt` fails that item even where this command
  passes — using one anyway is a project override with a stated reason, not a silent substitution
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
- **Audit scopes** become required the moment a repository holds more than one kind of Python — a
  FastAPI service and a Streamlit UI in one tree is the common case. A single-scope project can
  delete the section; the audit then treats the declared layers as applying everywhere.
- Do **not** restate framework rules here — the plugin already carries them, and a stale copy is
  worse than no copy. Reference them by ID.
- Rules of the project's own, on top of the framework's `RULES.md`, go in `PYTHON-RULES.md` at the
  project root, written from the plugin's `templates/PYTHON-RULES.md` — not in this block. This
  block keeps the settings, and its `### Overrides` table keeps the rubric items the project
  suspends.
- L2 and L3 rubrics belong to the project, not the plugin. See
  [../rubrics/README.md](../rubrics/README.md) for when an L2 rubric earns its own shared plugin
  instead.
