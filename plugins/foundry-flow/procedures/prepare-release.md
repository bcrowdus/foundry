# prepare-release — the Deploy stage's release: notes, the production approval, then the merge

Do the release half of stage 05, Deploy, for one run, once the technical lead has approved the
merge: write the release notes, ask the release manager to approve production and the product owner
to answer each product-judgement criterion, and merge the pull request only once both are written
in `RUN.md`. The releaser prepares the release and deploys nothing: the production step is run
after the merge by the person or the deploy job the project names.

Both approvals are written on the feature branch before the merge, so what is merged carries its
own authorization, and nothing is written after it (Brinn, 2026-12-02).

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block.
- What the person said: the run to work on, by its folder name, or nothing when only one run waits
  at Deploy.
- The stage contract: the project's own copy at `feature-run/stages/05_deploy/CONTEXT.md` if there
  is one, otherwise the framework's
  [templates/feature-run/stages/05_deploy/CONTEXT.md](../templates/feature-run/stages/05_deploy/CONTEXT.md).
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`, which names the
  release manager, the product owner and the production steps.
- The framework's [release notes template](../templates/stage-files/release-notes.md).

## Steps

1. **Find the run** and read its `RUN.md`. If the person named no run and more than one waits at
   Deploy, list them and ask which.
2. **Check that the review is done and the merge approved** (rule 2):
   - `05_deploy/review.md` is committed, is not a self-check, and its round left no blocking finding
     open, or the council accepted each one;
   - the *Approvals* table has the technical lead's `merge` row, in the table's exact shape.

   If either is missing, stop and say which. A file that exists is never an approval, and an
   approval said in chat counts only once its row is written.
3. **Write `05_deploy/release-notes.md`** from the template, reading `spec.md`, `evidence.md`,
   `review.md` and the change:
   - *What changes* is what a person using the product will notice, from the spec and the change.
   - *For the product owner to decide* lists each criterion `evidence.md` marked not certified
     (rule 6), with what to look at to judge it. Write "None." when there are none.
   - *Going to production* names the production step from `FLOW-RULES.md` `## Production steps`,
     who runs it, and how to undo it, each as the project has written it down. Where the project
     names no production step or no way to undo it, say so; do not invent one.
4. **Write the summary** at the top (rule 11), for the release manager and the product owner: what
   goes to production, what was checked, and what each of them is deciding. Write it with
   foundry-productivity's write-for-reader procedure, by name: the source is the rest of the release
   notes and `review.md`; the readers are the release manager and the product owner. Where
   write-for-reader cannot run, because foundry-productivity is not loaded or no fresh context can
   be started from here, keep the summary you wrote as a draft, **do not imitate the check**, and
   write "summary not cold-checked" in the stage 05 row, so it is checked before the approval is
   asked for.
5. **Record and commit.** Add "release notes written" to the stage 05 row in `RUN.md`, then commit
   `05_deploy/release-notes.md` and `RUN.md` by explicit path (rule 8): read `git status`, stage
   those two paths by name, re-read the staged diff, then commit. Never stage broadly.
6. **Ask for the production approval**, at every tier (rule 5): ask the release manager to approve
   production, and the product owner to answer each product-judgement criterion, pointing both at
   the release notes' summary. Then stop until they answer. Write each answer only as the person
   gave it: the release manager's `production` row in *Approvals*, recorded as where they said it;
   each product owner answer in *Decisions*, with the date and who answered. Never write an approval
   or an answer nobody gave.
7. **When an answer is no**, do not merge. A release manager's no, or a product owner's no on any
   criterion, is written in *Decisions* with the reason; the pull request stays open, and what they
   want changed starts a new run. Report it, and stop.
8. **Close the stage and merge.** Once the `merge` row, the `production` row and every product owner
   answer are written: write the date under Done in the stage 05 row, commit `RUN.md` by explicit
   path, and push the branch, so the merge carries the whole record. Read the *Approvals* table once
   more; then merge the pull request into the default branch (rule 4). Where the project cannot
   reach its code host from here, say the pull request is ready to merge, and stop.
9. **Report** in plain words: the path of the release notes, the approvals written, the merge, and
   that the production step is now for the person or the deploy job that runs it. The
   production-gate, where the project turns it on, refuses that step until every merged run has its
   production row.

## What the releaser never does

- **Run a production step**, or any command or tool `FLOW-RULES.md` names under
  `## Production steps`, even when asked to and even after the approval. It deploys nothing.
- **Merge before both rows are written**, the technical lead's `merge` row and the release
  manager's `production` row, with every product owner answer.
- **Write an approval row, or a product owner answer, that the person did not give.**
- **Decide a product-judgement criterion.** It lists each one for the product owner.

## On stop

Follow the contract's *On stop*. A release to a development or test environment needs no approval,
and the releaser may run one where the project names it as such. A production step that fails after
the merge is the person's or the deploy job's to handle, with the project's own way to undo it.
