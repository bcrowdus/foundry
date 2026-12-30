# Layer 3 — [Feature Name] Rubric

| Field | Value |
|---|---|
| Layer | 3 |
| Feature | [slug] |
| Blueprint | [`docs/architecture/[slug].md`](../../docs/architecture/) |
| Created | YYYY-MM-DD |
| Owned by | This project — committed with the feature, retired with it |

Invariants **unique to this feature**. Inherited obligations are referenced by ID, never repeated.

---

## Inherited obligations

Items from L0/L1/L2 this feature must satisfy and that are worth calling out because the feature is
where they are most likely to break. This is a pointer list, not a copy.

`applies: L0-06, L0-09, L1-07, L2-[ABC]-02`

---

## Feature items

| ID | Title | Severity | Verify |
|---|---|---|---|
| L3-[slug]-01 | [Title] | blocker | review |
| L3-[slug]-02 | [Title] | major | test |

**L3-[slug]-01 — [Title].** [Requirement, Pass/Fail decidable.]

**L3-[slug]-02 — [Title].** [Requirement.]

*Where a lasting record, such as a decision record, already defines a rule, prefer to point to it
("names match by the rule in decision record NNNN") over restating it. A restated copy can drift,
and an audit then fails correct code. The record's wording must still be Pass/Fail decidable.*

---

## Required test cases

**Mandatory, not suggestions.** L1-13 fails if a test named here does not exist. Names must be
valid pytest identifiers. List the expected inputs and outputs first, then only the failures that are
likely or could do serious harm (*What to Test* in the framework's testing guide).

| Test name | Key assertion |
|---|---|
| `test_[name]` | [The single thing this test must assert] |
| `test_[name]_[failure_mode]` | [What the failure path must do] |

*A local or generating model grading its own code with self-written tests inherits its own blind
spots. Spec-driven test names break that circularity — which is why the architect writes them
before any code exists.*
