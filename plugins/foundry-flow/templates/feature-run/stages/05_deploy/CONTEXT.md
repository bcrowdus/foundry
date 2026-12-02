# 05_deploy — review, merge, and release

One job: review the pull request in a fresh context, prepare the release once the technical lead
approves the merge, and merge it once the release manager approves production. The `reviewer` agent
reviews; the `releaser` agent prepares the release and merges. Neither deploys: the production step
is run after the merge by the person or the deploy job the project names.

## Inputs

- The run's `RUN.md`, `02_design/spec.md`, `03_build/plan.md` and `04_test/evidence.md`
- The pull request and its diff
- The project's `REVIEW.md`: which review passes to run, what counts as Important, and how many
  minor findings to report
- foundry-flow's `RULES.md`, and the project's `FLOW-RULES.md`, whose `## Production steps` names
  what reaches production

**Do not load** the building session's conversation. The reviewer must not have built the change
(rule 9).

## Process

1. **Open the pull request**, if Build did not, linking the run folder and the tracker item.
2. **Review it** (`reviewer`): run each pass `REVIEW.md` names, plus whether the change matches
   `spec.md` and `plan.md`. At tier L, check the work against each condition that put it in tier L,
   and give an unchecked claim no benefit of the doubt (rule 4). Mark each finding observed,
   reproduced or reasoned (rule 10).
3. **Route by what was found**, in the same rounds as Test (rule 10): round 1 back to Build; rounds 2
   and 3 to a council of three that votes fix or accept on each finding; after round 4, to the
   technical lead.
4. **Write `05_deploy/review.md`** with its `## Summary` for the technical lead (rule 11): what the
   change does, what the review found and how each finding was settled, and what they are
   approving. Commit it and `RUN.md` by explicit path (rule 8).
5. **Ask the technical lead to approve the merge**, and stop until the approval row is written in
   `RUN.md`.
6. **Prepare the release** (`releaser`): write `05_deploy/release-notes.md`, with a `## Summary` for
   the release manager and the product owner, and list each product-judgement criterion for the
   product owner to decide (rule 6).
7. **Ask the release manager to approve production**, and the product owner to answer each
   product-judgement criterion, and stop until the approval row and the answers are written in
   `RUN.md`. Write the stage 05 row's Done date, and push the branch.
8. **Merge** (`releaser`): the merge carries the whole record, and nothing is written after it.
   Then the person or the deploy job runs the production step, which the production gate refuses
   until every merged run has its production row (rule 5).

(Corrected 2026-12-02, Brinn, in the flow run's Review and Release stage: the order read "approve the
merge, then the `releaser` merges; prepare the release; approve production, and only then release".
That left the production row and the Done date to be written after the merge, on the default
branch. Both approvals now come before the merge, so the merged change carries its own
authorization.)

## Outputs

- `runs/<run>/05_deploy/review.md` and `runs/<run>/05_deploy/release-notes.md`
- The merged pull request. The production step is run afterwards, by the person or the deploy job
  the project names
- `runs/<run>/RUN.md`: the merge and production approval rows, and the stage 05 row

## Gate

- No blocking finding is open, or the council accepted each one.
- The merge approval row and the production approval row are both in `RUN.md` before the merge.
- Each product-judgement criterion has the product owner's answer in `RUN.md`.
- `review.md`, the release notes and `RUN.md` are committed.

## Human check

At every tier: the technical lead approves the merge, and the release manager approves production.
At the production approval the product owner decides each product-judgement criterion. No tier and
no project rule removes the production approval (rule 5).

## On stop

- **The production approval is missing.** Do not merge. Release to development or test only, never
  to production.
- **The project names no production step.** The production gate refuses nothing until
  `FLOW-RULES.md` names one; say so in the release notes, and the approval still stands before the
  merge.
- **The product owner rejects a product-judgement criterion.** Do not merge. The release does not
  go to production. What they want changed starts a new run.
