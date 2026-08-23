# Layer 2 — [Integration or Domain Name] Rubric

| Field | Value |
|---|---|
| Layer | 2 |
| Version | 0.1.0 |
| Applies to | [Any feature that reads from or writes to X] |
| Owned by | This project |

Items unique to this integration. **Never restate an inherited obligation** — reference it with
`applies:` instead. The layer model is `python/rubrics/README.md` in the framework; ask any Foundry
Python skill for it rather than storing a path here, which would go stale on the next upgrade.

Every item must be Pass/Fail decidable and carry a severity and a verify mode.

---

## Items

| ID | Title | Severity | Verify | Applies | Source |
|---|---|---|---|---|---|
| L2-[ABC]-01 | [Title] | blocker | review | L0-04 | seed |
| L2-[ABC]-02 | [Title] | major | test | — | promoted:YYYY-MM-DD |

---

## Requirements

**L2-[ABC]-01 — [Title].** [Requirement, stated so a reader can answer Pass or Fail without a
judgment call. Name the observable condition, not the intent.]

**L2-[ABC]-02 — [Title].** [Requirement.]

---

## Source values

| Value | Meaning |
|---|---|
| `seed` | Written up front from documentation or experience. **Verify against current vendor docs before enforcing** — rate limits and API versions change |
| `promoted:YYYY-MM-DD` | Entered on the second occurrence of a finding the audit caught but no item covered. The date is when it was promoted |

---

## Change log

| Date | Change |
|---|---|
| YYYY-MM-DD | Created. |
