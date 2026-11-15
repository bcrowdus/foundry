# Stage 03 — Build

**Purpose.** Make the change the spec describes, from a plan written before any code (p.19–20).

**Who does what.**

- The `developer` agent starts by writing the plan, and builds nothing until the plan is accepted
  (p.19). It reads `intent.md` and `spec.md` and writes `plan.md`.
- At tiers M and L, and for any High-risk work, the technical lead approves the plan before the
  build starts (p.20; [RULES.md](../../RULES.md) rule 4), reading the spec with it. The plan
  carries a summary written for them (rule 11). At tier S the build goes on at once.
- The developer builds the change with its tests, keeps `plan.md` in step with what it actually
  changes, and commits by explicit path (rule 8).
- Hooks guard the build: protected paths, the formatter and linter after each edit, credentials kept
  out of the diff, and `plan.md` kept in step with the change (p.20, 27, 40–41).

**The file it writes.** `plan.md`, with four sections (p.20): Files that change, Order of work,
Risks, Proof. Then the change itself and its tests, as commits on the feature's branch.

**Its gate.** `plan.md` is committed and matches the change; at tiers M and L, or High-risk, the
technical lead's approval of the plan is recorded in `RUN.md` before the first code commit; the
build, the tests and the linter pass (p.33).
