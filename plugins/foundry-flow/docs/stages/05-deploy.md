# Stage 05 — Deploy

**Purpose.** Review the pull request independently, merge it, and release it to production only
with a named person's authorization (p.36–41, 45).

**Who does what.**

- The `reviewer` agent runs in a fresh context ([RULES.md](../../RULES.md) rule 9). It runs the
  passes the project's `REVIEW.md` names (bugs, security, conformance to `spec.md` and `plan.md`),
  reports what counts as Important, and caps the minor findings (p.38–39). Each finding is marked
  observed, reproduced or reasoned (rule 10). A blocking finding goes back to Build in the same
  rounds, with the same council, as at Test (rule 10).
- The technical lead, as code owner, approves the pull request, at every tier (p.38; rule 4),
  reading the summary at the top of `review.md` (rule 11).
- The `releaser` agent then writes the release notes and prepares the release. It deploys nothing.
- The release manager authorizes production, at every tier (p.41, 45; rule 5). At that approval the
  product owner also decides any product-judgement criterion (rule 6).
- Once both approvals are written in `RUN.md`, the `releaser` merges the pull request, so the merge
  carries its own authorization. The person or the deploy job the project names then runs the
  production step. A hook, the production gate, refuses a step the project names as reaching
  production until every merged run has its production approval line.
  (Corrected 2026-12-02, Brinn: this said an agent merges once the technical lead's approval is
  written, and the release manager authorizes after; the production row was then written after the
  merge, on the default branch.)

**The file it writes.** `review.md` with the pull request's findings, and `release-notes.md`.

**Its gate.** `review.md` is committed; every blocking finding is fixed or answered; the technical
lead's merge approval and the release manager's production approval are recorded in `RUN.md`
before the merge (rule 2).
