# 05_deploy — review, merge, and release

One job: review the pull request in a fresh context, merge it once the technical lead approves, and
release it once the release manager approves. The `reviewer` agent reviews; the `releaser` agent
merges and prepares the release.

## Inputs

- The run's `RUN.md`, `02_design/spec.md`, `03_build/plan.md` and `04_test/evidence.md`
- The pull request and its diff
- The project's `REVIEW.md`: which review passes to run, what counts as Important, and how many
  minor findings to report
- foundry-flow's `RULES.md`, and the project's `FLOW-RULES.md`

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
   `RUN.md`. Then the `releaser` merges the pull request.
6. **Prepare the release** (`releaser`): write the release notes, with a `## Summary` for the release
   manager and the product owner, and list each product-judgement criterion for the product owner
   to decide (rule 6).
7. **Ask the release manager to approve production**, and stop until the approval row is written in
   `RUN.md`. Only then release to production (rule 5).

## Outputs

- `runs/<run>/05_deploy/review.md`, and the release notes
- The merged pull request, and the release
- `runs/<run>/RUN.md`: the merge and production approval rows, and the stage 05 row

## Gate

- No blocking finding is open, or the council accepted each one.
- The merge approval row is in `RUN.md` before the merge, and the production approval row before the
  release.
- Each product-judgement criterion has the product owner's answer in `RUN.md`.
- `review.md`, the release notes and `RUN.md` are committed.

## Human check

At every tier: the technical lead approves the merge, and the release manager approves production.
At the production approval the product owner decides each product-judgement criterion. No tier and
no project rule removes the production approval (rule 5).

## On stop

- **The production approval is missing.** Release to development or test only. Never to production.
- **The product owner rejects a product-judgement criterion.** The release does not go to
  production. What they want changed starts a new run.
