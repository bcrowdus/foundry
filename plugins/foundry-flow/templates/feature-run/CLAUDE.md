# feature-run — the router

Every feature this project builds moves through the stages below, one file per stage, each file
read by the next. Every session that works on a feature starts by reading this file. It names the
stages, the rules every stage obeys, and how to pick up a feature where it stopped.

## Where things are

| Path | What it holds |
|---|---|
| `runs/<date>-<name>/` | One folder per feature: its `RUN.md` and each stage's file, in a subfolder named after the stage |
| `runs/<date>-<name>/RUN.md` | The feature's record: the request, its tier, each stage's result, every approval, every decision |
| `FLOW-RULES.md` | This project's own rules, and who holds each approving role. May be absent |

**What ships with the framework, not in this folder:** foundry-flow's `RULES.md`, the rules no stage
may break, and each stage's contract, `stages/NN_<name>/CONTEXT.md`: what to read, what to do, what
to write, its gate, who checks it, and when to stop. A framework update fixes both. Every stage
reads `RULES.md`, then this project's `FLOW-RULES.md`; rule numbers below are `RULES.md`'s.

**A project may replace a stage's contract** by putting its own copy at
`stages/NN_<name>/CONTEXT.md` in this folder. That copy wins over the framework's, and from then on
a framework update no longer changes it.

## Run order

Each stage is done by its own agent, which ships with the framework and does that stage's work and
no other.

| # | Stage | Agent | Writes, in the run folder | Contract |
|---|---|---|---|---|
| 00 | Verify | `request-verifier`, in a fresh context | `00_verify/verify.md` — the request checked: the bug reproduced or the feature shown absent, any conflict with other work, and a verdict | `00_verify` |
| 01 | Plan | `intent-writer` | `01_plan/intent.md` — the problem and the outcome wanted, in plain words, with no design | `01_plan` |
| 02 | Design | `designer` | `02_design/spec.md` — what will be built and how each acceptance criterion is checked; sets the tier | `02_design` |
| 03 | Build | `developer` | `03_build/plan.md`, then the change and its tests | `03_build` |
| 04 | Test | `verifier`, in a fresh context | `04_test/evidence.md` — what was run for each criterion, and what was seen | `04_test` |
| 05 | Deploy | `reviewer`, in a fresh context; then `releaser` | `05_deploy/review.md` — the review's findings; then the merge and the release | `05_deploy` |
| 06 | Maintain | `monitor`, started by a scheduled check | A new run's `00_verify/verify.md`, the diagnosis, and `01_plan/intent.md`, when production shows a problem | `06_maintain` |

Stages 00 to 05 belong to one feature's run. Stage 06 is not part of a run: a scheduled check starts
it, and what it finds starts a new run.

**Starting a run is the decision that the work is wanted now.** A request nobody starts is not being
done. Once started, Verify runs on without asking, and its verdict routes the run:

| Verdict | The run |
| :-- | :-- |
| Proceed | Goes straight on to Plan |
| Closed: not a bug, already exists, or already fixed | Ends, with its evidence and a `## Summary` for whoever asked. New evidence reopens it |
| Parked: shown only by reading, with no run that shows it | Waits until a real run shows the fault |
| Needs a decision: a conflict, or a question no rule answers | Stops, as a decision request |

**Test and Deploy can send the work back to Build** (rule 10). A finding that is shown, not only
reasoned, goes back for a fix commit, and the check runs again in a fresh context. Each pass is a
round:

| Round | A shown finding |
| :-: | :-- |
| 1 | Goes back to Build |
| 2 or 3 | A council of three fresh agents votes fix or accept on each finding, weighing whether a real input ever reaches it. Two of three decides. All accepted: the round passes. Any fix vote: back to Build |
| 4 | No council. A finding still open goes to the technical lead |

## Who approves, by tier

The Design stage sets the feature's tier and writes the reason in `RUN.md` (rule 4). The tier decides
where the flow stops for a person. Every other step runs on without asking, including the spec.

| Tier | The release manager approves | The technical lead approves |
| :-- | :-- | :-- |
| S: small, Normal | production | the merge |
| M: new work, Normal | production | the plan, and the merge |
| L, or any High-risk | production | the plan, and the merge |

At the plan approval the technical lead reads the spec with the plan. Tier L keeps tier M's stops
and gets a deeper review at Test and Deploy. Once the merge and production approvals are both
written, an agent merges the pull request; the production step is run after that, by a person or the
project's deploy job.

`FLOW-RULES.md` names who holds each role. One person may hold several.

## What a person reads

Agents write their stage files for the next agent. A person reviewing one should not have to read
past that. So every stage file a person reads at an approval, every decision request, and every
report to a person starts with a `## Summary` written for them (rule 11): what was done or found,
what it means, and what they must decide, short, with the context someone needs who never saw the
conversation. It is written with foundry-productivity's writer and humanizer, and read by its cold
checker before anyone is asked to approve. `intent.md` is written for the product owner throughout.

**An approval counts only once it is written** as a row in the run's `RUN.md` *Approvals* table, in
the shape that table describes. An approval said in chat is not yet an approval. A stage file that
exists is never an approval.

## One stage, start to finish

1. **Read** this file, the run's `RUN.md`, and the stage's contract: this project's copy if there
   is one, otherwise the framework's. Load only what the contract's *Inputs* name.
2. **Check that the stage before is done** (rule 2): its file committed, its gate passed, and, where
   the tier keeps an approval at that point, the approval row written. If any is missing, stop and
   say which.
3. **Do the stage's one job.** Write its file into the run folder.
4. **Run the gate** the contract names. Write the result in the run's `RUN.md` stage table: the
   command or check, and whether it passed.
5. **Commit by explicit path** (rule 8): the stage's file and `RUN.md`, named one by one.
6. **If the tier keeps an approval here**, ask the person who holds that role, pointing them at the
   file's `## Summary`, and stop until the approval row is written. Otherwise go on to the next
   stage.

## Rules every stage obeys

- **A stage's output is a file, never a chat message** (rule 1). The next stage reads the file.
- **Do only the stage's one job.** Something found outside it goes in `RUN.md` under *Found along
  the way*, not into this stage's work.
- **A question no rule answers stops the work** (rule 7). Write it in `RUN.md` under *Decisions* as
  a decision request: the proposed action, its effect, the safeguards, and the exact decision
  needed. Then ask its owner and wait.
- **High-risk work is named, not assumed away** (rule 3). Work found to be High-risk part way
  through becomes tier L at once, and any approval tier L keeps is asked for before the next stage.
- **Evidence, not opinion.** A gate result is what was run and what it returned, not a summary of
  how it went.
- **Test and Deploy are checked by a context that did not build the change** (rule 9). A check run
  in the building session is a self-check, and says so.
- **Every finding says how it is known** — observed, reproduced or reasoned — and only a shown
  finding blocks (rule 10).

## How to resume

A feature's next stage is the first row of its `RUN.md` stage table not marked done. A stage with
commits but not done is resumed, not restarted: read what it already wrote before writing more.

To see where every feature stands, ask for the feature status. It reports each run, each stage's
file, and whether each approval the tier keeps is written. Where it cannot run, read each run's
`RUN.md` by the same rule: a file that exists is not an approval.
