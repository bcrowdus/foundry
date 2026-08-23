# Layer 0 — Universal Engineering Rubric

| Field | Value |
|---|---|
| Layer | 0 |
| Version | 1.2.0 |
| Applies to | All projects, all languages, all stacks |
| Owned by | The framework — a consuming project never edits this file |

**Stack-agnostic by design.** No language, framework, or tool name may appear in this layer. If an
item cannot be stated without naming a tool, it belongs in Layer 1.

Every item is **Pass/Fail decidable** by inspecting code, tests, or gate output. An item that needs
a judgment call is not a rubric item — it belongs in [../RULES.md](../RULES.md) and is raised in
advisory review instead. See [README.md](README.md) for the layer model.

---

## Items

| ID | Title | Severity | Verify |
|---|---|---|---|
| L0-01 | No secrets in source | blocker | review |
| L0-02 | Boundary input validation | blocker | review |
| L0-03 | No silent error swallowing | blocker | review |
| L0-04 | Explicit timeouts on external calls | blocker | review |
| L0-05 | Bounded retries with backoff | major | review |
| L0-06 | Idempotent external mutations | blocker | review |
| L0-07 | Structured boundary logging, no sensitive data | major | review |
| L0-08 | Tests exist and pass | blocker | gate |
| L0-09 | Batch failure isolation | major | test |
| L0-10 | Externalized configuration | major | review |
| L0-11 | Pinned dependencies | major | gate |
| L0-12 | UTC internally | major | review |
| L0-13 | Exact types for money | blocker | review |
| L0-14 | No dead code committed | minor | review |
| L0-15 | Public interfaces documented | minor | review |
| L0-16 | Guaranteed resource cleanup | major | review |
| L0-17 | Least-privilege integrations | major | review |
| L0-18 | A test per named failure mode | blocker | test |

---

## Requirements

**L0-01 — No secrets in source.** No credentials, API keys, tokens, or connection strings appear in
source code, config files committed to the repo, or test fixtures. All secrets load from environment
variables or a secret manager at runtime.

**L0-02 — Boundary input validation.** Every piece of data entering the system from outside (API
request, file, email, webhook, scraped page) is validated against an explicit schema or type contract
before any business logic touches it.

**L0-03 — No silent error swallowing.** No catch-all error handler discards an error without logging
it and either re-raising, returning a defined failure result, or recording it to a failure store.
Empty catch blocks are prohibited.

**L0-04 — Explicit timeouts on external calls.** Every network call, subprocess invocation, and
browser automation step declares an explicit timeout. No call relies on a library's unlimited or
implicit default.

**L0-05 — Bounded retries with backoff.** Retries on transient failures use a bounded attempt count
with backoff (and jitter where concurrent). Operations that are not idempotent are never
automatically retried without a duplicate guard.

**L0-06 — Idempotent external mutations.** Any operation that mutates external state (creates a
record, sends a payment instruction, posts a message) is either idempotent or guarded by a
deduplication key, so that a retry or replay cannot duplicate the effect.

**L0-07 — Structured boundary logging, no sensitive data.** Start, completion, and failure of each
externally-triggered operation is logged with a correlation identifier. Logs never contain
credentials, full financial account numbers, or personal data beyond what the log's purpose requires.

**L0-08 — Tests exist and pass.** Every new module ships with automated tests covering its happy
path, and the whole suite passes in the mechanical gate. Decided from the test runner's output.

> **Split 2026-08-23.** This item previously also required a test for "each failure mode named in
> the feature's Layer 3 rubric," which a passing test process cannot demonstrate — a green run
> proves the tests that exist pass, never that the required ones were written. That obligation is
> now **L0-18**, verified as a test rather than from gate output. Nothing was relaxed; one item that
> could only be half-decided became two that can each be decided fully.

**L0-09 — Batch failure isolation.** In batch processing, one failing item does not abort the batch.
Failed items are recorded with enough context to reprocess, and the batch reports partial-success
status.

**L0-10 — Externalized configuration.** No environment-specific values (URLs, paths, account
identifiers, feature toggles) are hardcoded. All configuration is externalized and documented with
defaults where safe.

**L0-11 — Pinned dependencies.** All third-party dependencies are version-pinned via a lockfile
committed to the repository. Decided from the **Lockfile** gate command, which asserts the file is
tracked by the repository — not merely present on the machine running the audit.

**L0-12 — UTC internally.** Timestamps are stored and computed in UTC with explicit timezone
information. Conversion to local time happens only at presentation or export boundaries.

**L0-13 — Exact types for money.** Monetary amounts are represented with exact decimal types or
integer minor units. Binary floating point is never used for money at any point, including
intermediate calculations.

**L0-14 — No dead code committed.** No commented-out code blocks, unreachable branches, or unused
exports are committed. Experiments live on branches, not in mainline files.

**L0-15 — Public interfaces documented.** Every public function, class, and endpoint documents its
purpose, inputs, outputs, and the failure modes a caller must handle.

**L0-16 — Guaranteed resource cleanup.** Files, network connections, browser sessions, and other
finite resources are released via language-appropriate guaranteed-cleanup constructs, including on
the error path.

**L0-17 — Least-privilege integrations.** Each external integration uses credentials scoped to only
the permissions the feature requires. Broad or admin-scoped tokens require a documented
justification.

**L0-18 — A test per named failure mode.** Every failure mode named in the feature's Layer 3 rubric
has a test that exercises it and asserts the defined behaviour. A failure mode named with no test,
or with a test that asserts something else, is a Fail — the audit confirms the assertion, not just
the name.

---

## Change log

| Date | Change |
|---|---|
| 2026-08-23 | v1.2.0. L0-08 split: it keeps "tests exist and pass" as `verify: gate`, and its failure-mode obligation becomes new item **L0-18** as `verify: test`. L0-11 unchanged in substance; it now names the **Lockfile** gate command that decides it, because the previous gate had no repository-state check. No ID reused, no obligation dropped. |
| 2026-08-16 | Converted from `L0-universal.json` v1.0.0. Item IDs, requirement text, severities, and verify modes are unchanged — only the format and the framing sections are new. |
