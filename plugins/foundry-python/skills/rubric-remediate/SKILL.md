---
name: rubric-remediate
description: Fix the items a rubric audit marked Fail, then re-audit only those items. Use after rubric-audit reports failures, or when the user asks to remediate, fix the audit findings, or close out a failed audit.
---

# Remediate a Failed Audit

A review that produces critiques with no defined path back to green is a dead end. This skill closes
the loop: apply fixes for the failed items, then **re-audit only those items**.

## Invocation

Normally called by a project agent immediately after [`rubric-audit`](../rubric-audit/SKILL.md),
with that audit's structured result. Callable directly too.

| Argument | Default when absent |
|---|---|
| `failed_items` — IDs to fix | Re-run `rubric-audit` on the same scope to obtain them |
| `scope` — the code under audit | The scope from the prior audit |
| `max_loops` — remediation attempts before escalating | 2 |

## Steps

1. **Take the failed items as the work list.** Fix nothing else. A remediation pass that also
   refactors adjacent code makes the re-audit meaningless, because a regression cannot be attributed.

2. **Fix each failed item at its root, not at the symptom.** A missing timeout gets a timeout in the
   client's construction, not a `# noqa` and not a narrower assertion in the test. If an item cannot
   be fixed without a design change, say so and stop — that is a decision for the human.

3. **Re-run the gate.** Every fix must leave lint, types, and tests green before the re-audit is
   worth running.

4. **Re-audit only the previously failed items.** For each: Pass or Fail with a one-line
   justification. Do **not** re-open passed items — except to check whether a fix introduced a
   regression in one, which is the single reason to look outside the work list.

5. **Escalate rather than thrash.** After `max_loops` attempts with items still failing, stop and
   report. Two failed loops is the signal that the task exceeds what this pass can do; a third
   attempt burns budget without new information. Name what is still failing and what you think is
   blocking it.

6. **Do not commit.** Leave the fixes unstaged for review.

7. **Report:** items fixed, items still failing, any regression the re-audit caught, the loop count
   reached, and the gate result.

## Output shape

```
## Remediation — loop 1 of 2

| ID | Prior | Now | Fix |
|---|---|---|---|
| L1-07 | FAIL | PASS | Explicit Timeout(10.0, connect=5.0) on the shared client |
| L2-MON-02 | FAIL | FAIL | Retry-After parsed, but no test simulates the 429 yet |

**Regressions:** none
**Gate:** PASS
**Still failing:** L2-MON-02 — needs a respx fixture; escalating is not yet warranted, one loop left
```

## Rules

- **Never mark an item Pass without the evidence that decides it.** A fix you wrote is not proof the
  item passes; the same verify mode that failed it must now clear it.
- **Never widen the scope to make an item pass** — deleting the assertion, loosening the type, or
  excluding the file from coverage is a failed remediation reported as a success.
- **Never suppress rather than fix.** A `noqa`, a `type: ignore`, or a coverage exclusion added
  during remediation is reported as a Fail with the suppression named, unless the project's
  overrides table already allows it.
