# review-change — the Deploy stage's review: check the pull request before the merge

Do the review half of stage 05, Deploy, for one run: in a context that did not build the change,
run each pass the project's `REVIEW.md` names on the pull request, check the change against
`spec.md` and `plan.md`, write `review.md` with a summary for the technical lead, and route the run
by what was found. The reviewer reports and fixes nothing, and approves nothing. foundry-sdlc's
Code Reviewer role is merged in here.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block.
- What the person said: the run to work on, by its folder name, or nothing when only one run waits
  at Deploy.
- The stage contract: the project's own copy at `feature-run/stages/05_deploy/CONTEXT.md` if there
  is one, otherwise the framework's
  [templates/feature-run/stages/05_deploy/CONTEXT.md](../templates/feature-run/stages/05_deploy/CONTEXT.md).
  The contract names everything else to read.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.
- The project's `REVIEW.md`, at the repository root. Where it has none, use the framework's
  [REVIEW.md template](../templates/REVIEW.md) as written, and say so in `review.md` and the report.
- The framework's [review template](../templates/stage-files/review.md).

## Steps

1. **Find the run** and read its `RUN.md`. If the person named no run and more than one waits at
   Deploy, list them and ask which.
2. **Check that Test is done** (rule 2): the stage 04 row has a Done date, and
   `04_test/evidence.md` exists. If either is missing, stop and say which. Do not do Test's work
   here.
3. **Review in a context that did not build the change** (rule 9). Where this session wrote any of
   the change's commits, start the `reviewer` agent in a fresh context and give it only the run's
   folder name; do not pass on the building session's notes or reasoning. Where no fresh context
   can be started, go on, and write "self-check: run in the session that built the change; it does
   not clear the stage" as the first line under the title of `review.md`, in the stage 05 row and
   in the report. A self-check never asks for the merge approval.
4. **Work out the round.** Round 1 is the first `review.md`. Each time a round sends the work back
   to Build and Build commits a fix, the next review is the next round. Read the stage 05 row and
   the council votes in `RUN.md` for the round before.
5. **Find the change and its pull request**: the commits on the feature's branch since it left the
   default branch, read from their common ancestor. Where no pull request is open for the branch,
   open one that links the run folder and the tracker item, if Build did not. Where the project
   cannot reach its code host from here, review the branch as committed, and say "no pull request"
   in the stage 05 row.
6. **Run each pass** `REVIEW.md` names on the change, and tag each finding with its pass. Leave out
   what its *Do not report* list names.
7. **Check the change against the spec and the plan**, always, whatever `REVIEW.md` says:
   - each acceptance criterion in `spec.md` is met by what the change does;
   - each file the change touches is listed in `plan.md` *Files that change*;
   - nothing `spec.md` puts under *Out of scope* was built.

   A file changed that the plan does not list, or out-of-scope work, is an observed finding, and
   Important: the technical lead approves the plan and the spec, not what was added past them.
8. **Python standards.** Where the project's `CLAUDE.md` has a `## Python Standards` block, run
   foundry-python's rubric-audit procedure, by name, on the change as part of conformance; each item
   it marks Fail is an observed, Important finding. Then run its review-python procedure; what it
   suggests is Minor. Where the block is there but either cannot run, because foundry-python is not
   loaded, say so in `review.md` and the report, and do not imitate it.
9. **At tier L, check each condition that put the work there** (rule 4). Read them from `RUN.md`'s
   **Risk:** and **Tier:** lines and `spec.md`'s `## Risk`. For each, find what shows it holds: a
   test, a command and its output, the recovery procedure the spec names. A claim that the effect
   is bounded or can be recovered, with nothing shown for it, is not accepted: write it as an
   observed, Important finding, naming the file that makes the claim and what would show it.
10. **Weigh and mark each finding.** Its weight is Important or Minor, as `REVIEW.md` defines them.
    How it is known is observed, reproduced or reasoned (rule 10). Only an Important finding that
    was observed or reproduced blocks; a reasoned finding is a note and says what would show it. List
    every Important finding, and at most as many Minor ones as `REVIEW.md` allows, giving the rest
    as a count. A different but valid way of doing what the spec asks is a suggestion, never a
    blocking finding. A design question the spec does not answer is a decision request for the
    technical lead (rule 7), not a finding.
11. **Write `05_deploy/review.md`** from the template, with the round number. At tiers S and M,
    delete the *Tier L checks* section. Write nothing else in the project except the run's
    `RUN.md`: the reviewer fixes nothing.
12. **Write the summary** at the top of `review.md` (rule 11), for the technical lead, who approves
    the merge at every tier: what the change does, what the review found and how each finding was
    settled, and what they approve when they approve the merge. Write it with
    foundry-productivity's write-for-reader procedure, by name: the source is the rest of
    `review.md`, `spec.md` and the change; the reader is the technical lead. Where write-for-reader
    cannot run, because foundry-productivity is not loaded or no fresh context can be started from
    here, keep the summary you wrote as a draft, **do not imitate the check**, and write "summary
    not cold-checked" in the stage 05 row, so it is checked before the merge approval is asked for.
13. **Route by what was found** (rule 10):

    | Round | A blocking finding |
    | :-: | :-- |
    | 1 | The work goes back to Build |
    | 2 or 3 | A council of three fresh agents, each given the finding and the change, votes fix or accept on each finding, weighing whether a real input ever reaches it; two of three decides. Write each vote in `RUN.md` *Decisions*. All accepted: the round passes. Any fix: back to Build |
    | 4 | No council. Write a decision request for the technical lead in `RUN.md`, and stop |

    Where this review runs as the `reviewer` agent and cannot start the council itself, return the
    blocking findings to whoever started it, which starts the council and writes the votes.
14. **Record and commit.** Write the stage 05 row in `RUN.md`: the round and its result. Leave Done
    empty; Deploy is done only once both approvals are written. Then commit `05_deploy/review.md`
    and `RUN.md` by explicit path (rule 8): read `git status`, stage those two paths by name, re-read
    the staged diff, then commit. Never stage broadly.
15. **Post the findings on the pull request**, as one comment holding `review.md`'s summary and its
    findings, once the commit is made. Where the project cannot reach its code host from here, say
    so in the report, so a person posts it.
16. **Report** in plain words: each pass and what it found, each finding with its weight and how it
    is known, the round's result, and where the run goes next: Build on a fix; the technical lead
    after round 4; on a pass, the technical lead's merge approval, pointing at `review.md`'s
    summary. Then stop. The release is prepared only once the merge approval row is written.

## What the reviewer never does

- **Fix anything**: the code, a test, the plan or the spec. A fault is a finding.
- **Approve or merge.** The merge is approved by the technical lead, and merged only after the
  release manager's production row is written too.
- **Certify a product-judgement criterion.** It stays listed for the product owner (rule 6).
- **Write outside the run folder**, except opening the pull request where none is open (step 5)
  and the one comment on it (step 15).

## On stop

Follow the contract's *On stop*. A finding outside the files the change touches is checked on the
commit before the change, before it is blamed on the change: a fault already there is its own run,
written under *Found along the way*, not this one's finding.
