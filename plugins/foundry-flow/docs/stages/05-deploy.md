# Stage 05 — Deploy

**Purpose.** Review the pull request independently, merge it, and release it to production only
with a named person's authorization (p.36–41, 45).

**Who does what.**

- The `reviewer` agent runs in a fresh context ([RULES.md](../../RULES.md) rule 9). It runs the
  passes the project's `REVIEW.md` names (bugs, security, conformance to `spec.md` and `plan.md`),
  reports what counts as Important, and caps the minor findings (p.38–39). Each finding is marked
  observed, reproduced or reasoned (rule 10).
- The technical lead, as code owner, approves and merges the pull request, at every tier (p.38;
  rule 4).
- The `releaser` agent writes the release notes and prepares the release.
- The release manager authorizes production, at every tier (p.41, 45; rule 5). At that approval the
  product owner also decides any product-judgement criterion (rule 6). A hook, the production gate,
  blocks a release to production without the recorded approval line.

**The file it writes.** `review.md` with the pull request's findings, and the release notes.

**Its gate.** `review.md` is committed; every blocking finding is fixed or answered; the technical
lead's merge approval and the release manager's production approval are recorded in `RUN.md`
(rule 2).
