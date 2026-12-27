# Guide 12: Tooling — ruff + pyright

## Scope

Configuring the tools that enforce these standards mechanically, so code review spends its time on
judgment calls instead of mechanics.

**The division of labor:**

| Tool | Owns | Runs |
|---|---|---|
| `ruff format` | Formatting | On save, and in CI |
| `ruff check` | Linting — naming, imports, bug patterns, complexity | On save, and in CI |
| `pyright` | Type checking — whether the annotations are true | In the editor, and in CI |

**A rule a tool can enforce should never appear in a review comment.** That is the whole point of
this guide.

---

## Why These Three

**ruff over pylint.** Ruff has ported the pylint rules that matter (the `PL` set), runs 10–100×
faster, and also formats — replacing black and isort. Pylint's remaining unique checks are
`duplicate-code` (noisy) and cyclic-import detection. Running both means two tools reporting
overlapping diagnostics from separate config files.

**pyright over mypy.** If you use VS Code, Pylance already runs pyright on every keystroke. Putting
mypy in CI gives you two type checkers with different inference rules disagreeing — clean in the
editor, red in CI. That mismatch is the fastest way to teach a team to ignore type errors. Matching
CI to the editor is what decides it.

The old argument for mypy was plugins, and it no longer applies to this stack: SQLAlchemy 2.0's
`Mapped[]` style is native PEP 484, and Pydantic v2 supports both checkers by design.

pyright needs Node. `pip install pyright` fetches a runtime automatically; if that is unwelcome in
CI, `basedpyright` is a pip-native fork of the same engine.

---

## Install

```bash
pip install ruff pyright
```

Pin both in your dev dependencies. A ruff or pyright upgrade can introduce new diagnostics and turn
CI red on a commit that changed nothing — pin the version and upgrade deliberately.

---

## What Each Rule Set Enforces

Mapping from the non-negotiable rules in `CLAUDE.md` to what actually checks them:

| Rule | Enforced by | Coverage |
|---|---|---|
| 1. Type hints on every signature | `ANN` + pyright | Full |
| 2. Constructor injection | — | **Human review only** |
| 3. Interface (`Protocol`/`ABC`) first | — | **Human review only** |
| 4. No magic numbers | `PLR2004` | Partial — catches comparisons, not `sleep(300)` |
| 5. Guard clauses at entry | `RET505`, `SIM102`, `PLR0911` | Partial — catches the shape, not the intent |
| 6. Single responsibility | `PLR0912`, `PLR0915`, `C901` | Proxy only — measures size, not cohesion |
| 7. Meaningful names | `N` (pep8-naming) | Convention only — cannot judge meaning |
| 8. Small functions | `PLR0915`, `C901` | Full |
| 9. No bare `except` | `E722`, `BLE001` | Full |
| 10. `async def` for I/O | `ASYNC` | Catches blocking calls inside async |
| 11. No mutable default argument | `B006` | Full |
| 12. Timezone-aware datetimes | `DTZ` | Full |

Additional guide rules with tool coverage:

| Guide rule | Code |
|---|---|
| No commented-out code | `ERA001` |
| No `from x import *` | `F403`, `F405` |
| Absolute imports, not relative | `TID252` |
| `logger.info("msg %s", x)`, not an f-string | `G004` |
| No SQL built with f-strings | `S608` |
| `raise ... from exc` | `B904` |
| No `print()` | `T201` |
| `Optional[X]` → `X \| None`, `List` → `list` | `UP` |
| `== None` → `is None` | `E711` |

**Rules 2 and 3 have no tool.** Constructor injection and interface-first design are structural
judgments no linter can make. They are what code review is for — see
[11-code-review.md](11-code-review.md).

---

## ruff Configuration

Merge into `pyproject.toml`. A copyable version lives at
[`templates/pyproject-tooling.toml`](../templates/pyproject-tooling.toml).

```toml
[tool.ruff]
line-length = 100
target-version = "py312"
src = ["app", "tests"]

[tool.ruff.lint]
select = [
    "F",      # pyflakes — undefined names, unused imports
    "E", "W", # pycodestyle
    "I",      # isort — import order
    "N",      # pep8-naming
    "UP",     # pyupgrade — modern syntax
    "ANN",    # flake8-annotations — rule 1
    "ASYNC",  # flake8-async — rule 10, blocking calls in async
    "S",      # flake8-bandit — security
    "BLE",    # flake8-blind-except — rule 9
    "B",      # flake8-bugbear — rule 11 and much else
    "A",      # flake8-builtins — shadowing
    "C4",     # flake8-comprehensions
    "DTZ",    # flake8-datetimez — rule 12
    "T20",    # flake8-print
    "PT",     # flake8-pytest-style
    "RET",    # flake8-return — rule 5
    "SIM",    # flake8-simplify
    "TID",    # flake8-tidy-imports
    "PTH",    # flake8-use-pathlib
    "ERA",    # eradicate — commented-out code
    "PL",     # pylint — complexity, rules 6 and 8
    "TRY",    # tryceratops — exception antipatterns
    "G",      # flake8-logging-format
    "C90",    # mccabe complexity
    "RUF",    # ruff-specific
]

ignore = [
    "ANN401",  # allow `Any` where it is genuinely correct
    "TRY003",  # long messages in raise — our custom exceptions do this deliberately
    "S104",    # binding 0.0.0.0 is correct inside a container
]

[tool.ruff.lint.per-file-ignores]
"tests/**/*.py" = [
    "S101",     # assert is the point of a test
    "PLR2004",  # literal comparisons are clearer than constants in tests
    "ANN201",   # test functions need no return annotation
    "ARG001",   # pytest fixtures arrive as unused-looking arguments
]
"**/__init__.py" = ["F401"]           # re-exports
"alembic/versions/*.py" = ["ALL"]     # generated

[tool.ruff.lint.pylint]
max-args = 5          # rule 4 says aim for 2; 5 is the hard failure line
max-statements = 30

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"

[tool.ruff.lint.isort]
known-first-party = ["app"]
```

Two configuration choices worth explaining:

**`max-args = 5`, not 2.** Guide 01 says aim for two parameters. That is a target for review, not a
build break — set the tool at the point where the design is genuinely wrong, or people start writing
`# noqa` reflexively and stop reading any of the diagnostics.

**`per-file-ignores` for tests is not optional.** `S101` flags every `assert`, so without that entry
the security rules make the entire test suite unlintable. This is the single most common reason
teams disable a rule set wholesale when they only needed to scope it.

---

## pyright Configuration

```toml
[tool.pyright]
include = ["app", "tests"]
exclude = ["**/__pycache__", "**/.venv", "alembic/versions"]
typeCheckingMode = "strict"
pythonVersion = "3.12"
reportMissingImports = true
reportMissingTypeStubs = false
```

**Set `typeCheckingMode` explicitly.** The default has changed between pyright releases; pinning it
in config means an upgrade cannot silently change what CI enforces.

**A new project starts at `strict`.** L1-02 is a blocker and it grades the configured mode, not just
the exit status — a clean run in `basic` still fails it. Starting strict costs almost nothing on an
empty codebase and is the only setting that passes the audit.

### Graduating to Strict on an existing codebase

Start at `basic` **only when adopting into code that already exists**. Going straight to `strict`
there produces hundreds of `reportUnknownMemberType` errors originating in third-party libraries,
and it gets switched off within a day. Accept that L1-02 fails for the duration — that pressure is
the point, and a rubric that quietly passed a weaker mode would be worth less than the time it saved.

Once `basic` is clean, move up one rule at a time rather than flipping the mode:

```toml
typeCheckingMode = "basic"
reportUnnecessaryIsInstance = "error"
reportUnnecessaryComparison = "error"
reportUntypedFunctionDecorator = "error"
reportPrivateUsage = "error"
reportUnnecessaryTypeIgnoreComment = "error"   # catches suppressions that no longer apply
```

`reportUnnecessaryTypeIgnoreComment` is the highest-value one on that list — stale `# type: ignore`
comments accumulate and quietly hide real errors long after the original problem was fixed.

Switch `typeCheckingMode = "strict"` only once those pass cleanly.

---

## Pre-Commit

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8          # pin; bump deliberately
    hooks:
      - id: ruff-check
        args: [--fix]
      - id: ruff-format
        types_or: [python, pyi, jupyter] # not Markdown
```

```bash
pip install pre-commit && pre-commit install
```

**Keep pyright out of pre-commit.** It needs the full dependency set resolved to be accurate, which
makes the hook slow and produces false errors in a partial environment. Type checking belongs in the
editor (instant) and in CI (authoritative).

---

## CI

```yaml
# .github/workflows/quality.yml
name: quality

on: [push, pull_request]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -e ".[dev]"
      - run: ruff format --check src tests # your source and test folders
      - run: ruff check .
      - run: pyright
      - run: pytest -m "not integration"
```

`ruff format --check` fails rather than rewriting — CI verifies, it does not edit.

---

## Adopting on an Existing Codebase

Turning all of this on at once produces thousands of errors and gets reverted. Sequence it:

1. **`ruff format` the whole repo in one commit.** Do nothing else in that commit — it touches every
   file and would bury any real change in the diff.
2. **Enable `F` and `E` only.** Fix what appears. These are almost all genuine bugs.
3. **Add rule sets a few at a time**, fixing as you go. `B`, `DTZ`, `ASYNC`, and `S` give the best
   bug-per-diagnostic ratio; `ANN` gives the most diagnostics.
4. **Add pyright at `basic`** with `reportMissingTypeStubs = false`.
5. **Use `# noqa: RULE` with a reason** for the genuine exceptions, never a bare `# noqa`. A bare one
   suppresses every rule on that line, including ones added later.

For a large legacy area, `exclude` the directory outright and remove the exclusion when you next
work in it. That is more honest than a repo-wide relaxation of the rules everywhere else.

---

## Gotchas

| Symptom | Cause |
|---|---|
| Every test file is a wall of errors | Missing the `S101` per-file ignore |
| Formatter and linter fight over the same line | A formatter-conflicting rule is enabled (`COM812`, `ISC001`, `Q000`, `E111`–`E117`) |
| `== False` flagged in a SQLAlchemy filter | Correct — use `.is_(False)`; see [04-data-access.md](04-data-access.md) |
| CI red on a commit that changed no code | Unpinned ruff or pyright picked up new rules |
| Editor and CI disagree | Pylance and CI pyright are on different versions, or CI is running mypy |
| `Depends()` defaults flagged by `B008` | Expected for FastAPI — add `"B008"` to `ignore`, or use `Annotated[...]` parameter syntax |
| Alembic migrations produce hundreds of errors | Missing the `alembic/versions` exclusion |

The `B008` one catches everyone: `service: UserService = Depends(get_user_service)` is a function
call in a default argument, which is a genuine bug pattern everywhere *except* FastAPI, where it is
the documented API. Either ignore the rule or move to `Annotated[UserService,
Depends(get_user_service)]`, which sidesteps it entirely.
