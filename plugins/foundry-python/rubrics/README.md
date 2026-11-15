# The Rubric Layers

A rubric is the **blocking subset** of the standards, written so each item is Pass/Fail decidable.
Everything else lives in [../guides/](../guides/) and is raised in advisory review.

**The membership test:** an item belongs in a rubric only if you would block a merge on it. If you
would ever say *"leave this as-is,"* it is guide material, not a rubric item.

---

## The four layers

| Layer | Scope | Lives in | Edited by |
|---|---|---|---|
| **L0** | Universal engineering — no language or tool names | This plugin, [L0-universal.md](L0-universal.md) | The framework |
| **L1** | One stack. Python/FastAPI here; another stack gets its own file | This plugin, [L1-python-fastapi.md](L1-python-fastapi.md) | The framework |
| **L2** | One integration or domain — Monday.com, a payment portal, invoice parsing | **The consuming project**, or a shared plugin where 2+ projects use the integration | The project, via promotion |
| **L3** | One feature. Generated per feature, committed with it, dies with it | **The consuming project** | The `architect-feature` skill |

L0 and L1 ship with the framework and are read-only to a project. L2 and L3 belong to whoever owns
the domain — which is never the framework. A framework that globs for `L2-monday-*.md` has taken a
dependency on Monday.com.

---

## How layers are discovered

**They are declared, never globbed.** The consuming project's `CLAUDE.md` carries a
`## Python Standards` block (from [../templates/consuming-CLAUDE.md](../templates/consuming-CLAUDE.md))
that lists the layers in force. Every skill reads that block and grades exactly what it is handed.

A project that adds a Layer 2 rubric and forgets to declare it gets a warning from
[`rubric-audit`](../skills/rubric-audit/SKILL.md), not silent inclusion.

---

## Which command decides each `verify: gate` item

**Every `gate` item names the command that settles it, and the list is checked.** An item whose text
outgrows its command is the failure mode this table exists to prevent: the audit reads a green run
and reports Pass for an obligation the run never examined. It has happened three times — L0-08 twice
and L1-19 once — so the mapping is written down rather than assumed.

| Item | Decided by | What that command actually observes |
|---|---|---|
| L0-08 | Tests | The suite passed. Not which modules have tests — that is L0-19, `verify: test` |
| L0-11 | Lockfile | A named file is tracked. Not whether it pins every dependency — that is L0-20, `verify: review` |
| L1-01 | Lint | ruff exited clean over the paths it lints, `RUF100` included. Not whether a `noqa` is *explained* — that is L1-30, `verify: review` |
| L1-02 | Types | pyright exited clean, and the committed config reads `strict` |
| L1-14 | Coverage | Line coverage met `--cov-fail-under` |
| L1-16 | Lint | ruff's `T20` found no `print()` anywhere it lints. An entry point that prints declares a `per-file-ignores` entry, so the exemption is in the config rather than stated in words only |
| L1-19 | Lockfile | A named file is tracked. Not which tool produced it (L1-31) or which interpreter runs (L1-29), both `verify: review` |
| L1-20 | Lint + Types | ruff `ANN` and pyright, **over the paths the config lints**; the template exempts `tests/` return annotations and `alembic/versions/` entirely |
| L1-24 | Lint | ruff `B006` found no mutable default |

`check_gate_coverage()` in `scripts/validate_repo.py` fails the build if a `gate` item is missing
from this table, or the table names an item that is no longer `gate`. It cannot judge whether the
item's wording has come to claim more than the command checks — a person does that when adding the row, which is the point of
making the row mandatory.

---

## How scope is decided

A layer says *what* is graded. A scope says *where*. They are different questions, and conflating
them is how a rubric written for one kind of code starts producing false failures against another.

L1 is a **stack** layer: Python 3.12+ FastAPI backends, requiring async database, HTTP, queue, and
file I/O. A repository that also holds a Streamlit UI holds Python that is synchronous and
rerun-driven by design. Grading the UI against L1 yields either invented failures or an awkward
event-loop bridge written to satisfy an audit rather than a user.

**The boundary is declared, like the layers themselves.** The consuming project's
`## Python Standards` block carries an **Audit scopes** table — paths, the layers in force for
them, and any item excepted with a concrete reason. The reference shape for a Python web project:

```text
Streamlit UI → FastAPI API → services → async SQLAlchemy → PostgreSQL
                         ↘ external clients / background work
```

- The UI never reaches the database directly. That single constraint is what makes the split
  honest — the UI is exempt from the async I/O items because it does no I/O those items govern.
- The API package receives the complete L0/L1 audit.
- The UI package is a separate scope, keeping L0 and its own L3 items.
- A synchronous-I/O exception is written down as an override with a reason, never assumed.

An unscoped path is **not audited**, and [`rubric-audit`](../skills/rubric-audit/SKILL.md) says so
rather than grading it by default. Silence about what was skipped reads as coverage.

**Why this is not a new layer.** A second stack — TypeScript, C# — gets its own L1 file, as this
one's header says. A second *kind of Python* is not a second stack; it is the same stack rubric
applied to a narrower set of paths. If the exception list for a scope grows past about three items,
that is the signal to split L1 into composable layers (Python core / FastAPI / UI) instead, and the
signal is worth waiting for: the split costs a schema change, an audit change, and a migration.

---

## ID conventions

- `L0-NN`, `L1-NN` — framework layers, zero-padded, **stable forever**. An obsolete item is marked
  withdrawn in the change log; its number is never reused.
- `L2-<INTEGRATION>-NN` — e.g. `L2-MON-07`. The infix keeps two integrations from colliding.
- `L3-<feature-slug>-NN` — scoped to the feature.

**Never restate an inherited item.** A Layer 2 or 3 item that also depends on an inherited
obligation references it: `applies: L0-06, L1-07`. Two sources of truth for one invariant is how
rubrics rot.

---

## Item fields

| Field | Values | Meaning |
|---|---|---|
| `severity` | `blocker` \| `major` \| `minor` | `blocker` fails the audit outright |
| `verify` | `gate` \| `test` \| `review` | How the item is decided — see below |

**`verify: gate`** — decided by ruff, pyright, pytest, or coverage. The audit skill **reads gate
output** and never re-judges these by eye. An LLM eyeballing "is coverage ≥ 80%?" is strictly worse
than reading `pytest --cov`.

**`verify: test`** — decided by the existence and behavior of a named test. The audit confirms the
test exists and asserts the right thing.

**`verify: review`** — decided by reading the code. This is where audit attention belongs, because
it is the only category no tool can settle.

---

## The promotion flywheel

When [`rubric-audit`](../skills/rubric-audit/SKILL.md) finds something no existing item covers, it
reports it as an **uncovered finding**. On the **second** occurrence of the same failure class,
[`promote-finding`](../skills/promote-finding/SKILL.md) writes it into the project's Layer 2 file
with `source: promoted:YYYY-MM-DD`.

Second occurrence, not first — one finding is an incident, two is a pattern, and a rubric that grows
on every incident becomes noise nobody reads.

Promotion targets **Layer 2 only.** A finding that genuinely belongs in L0 or L1 is a pull request
against this plugin, deliberately, with a stated reason — because it changes the rules for every
project at once.
