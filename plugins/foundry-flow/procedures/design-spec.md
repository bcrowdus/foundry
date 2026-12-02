# design-spec — the Design stage: decide what will be built and how it will be checked

Do stage 02, Design, for one run: write `spec.md`, the target the build aims at, classify the work
Normal or High-risk, and set its tier. This joins the playbook's design pass with foundry-sdlc's
Architect role: the smallest change that meets the need, with one to four acceptance criteria and
how each will be checked.

## Inputs

- The project root: the current working directory. Its `CLAUDE.md` names the workspace in its
  `## Feature Flow` block; `feature-run/` when it names none.
- What the person said: the run to work on, by its folder name, or nothing when only one run is
  waiting at Design.
- The stage contract: the project's own copy at `feature-run/stages/02_design/CONTEXT.md` if there
  is one, otherwise the framework's
  [templates/feature-run/stages/02_design/CONTEXT.md](../templates/feature-run/stages/02_design/CONTEXT.md).
  The contract names everything else to read.
- The framework's [RULES.md](../RULES.md), then the project's `FLOW-RULES.md`.
- The framework's [triage rubric](../docs/triage-rubric.md), [choice rubric](../docs/choice-rubric.md)
  and [spec template](../templates/stage-files/spec.md).

## Steps

1. **Find the run** and read its `RUN.md`. If the person named no run and more than one waits at
   Design, list them and ask which. If the workspace or the run does not exist, stop and say so.
2. **Check that Plan is done** (rule 2): the stage 01 row in `RUN.md` has a Done date, and
   `01_plan/intent.md` exists. If either is missing, stop and say which. Do not do Plan's work here.
3. **Read what is there before deciding anything.** Read `00_verify/verify.md`, `01_plan/intent.md`,
   the project's own skills and standards for the area, and the code the change touches. Treat the
   intent as what is wanted and the code as what is; where they disagree, the code is the fact and
   the intent is the hypothesis.
4. **Write `02_design/spec.md`** from the template, following the contract's *Process*. What the
   contract leaves to this procedure:
   - **The smallest change that meets the need.** Say what is out of scope, so nobody builds it by
     accident. Do not invent product behaviour to make the spec complete: a gap in the intent is a
     question, not a design.
   - **One to four acceptance criteria**, each with **Checked by:** (a test, command, query or
     comparison someone can run) and **Kind:** objective or product judgement (rule 6). Prefer a
     criterion a check can prove. Never drop a criterion to keep the count down: where the intent
     needs more than four, the work is more than one run, and that is a decision request.
   - **The risk.** Ask rule 3's three questions in order, about what the change will do, not what
     the application is about. Write the classification and the reason on the **Classification:**
     line in `## Risk`.
5. **Set the tier.** Walk the triage rubric's rows in order; the first that matches decides, and the
   higher tier wins when unsure (rule 4). High-risk work is tier L. In the run's `RUN.md`, replace
   the two `not set` lines with:

   ```markdown
   - **Risk:** Normal | High-risk — [the reason]
   - **Tier:** S | M | L — triage rubric row [N]: [the reason]
   ```

6. **Settle each open choice.** An open question `intent.md` left for Design, or a choice between
   options no recorded rule answers, is scored with the choice rubric. Where its bar is met, write
   the choice and its score in `## Design`. Below the bar, write a decision request in `RUN.md`
   (rule 7), commit what is written, and stop.
7. **Carry each "to fetch" item** from `verify.md` and `intent.md` into `## To fetch`, or write
   "None." Do not answer one or guess at it; where the design rests on one, say so in `## Design`.
8. **Python standards.** Where the project's `CLAUDE.md` has a `## Python Standards` block, run
   foundry-python's architect-feature procedure, by name, on this design. It writes a blueprint and
   a Layer 3 rubric; name both paths in `## Design`, and commit them with `spec.md` (step 10). Where
   the block is there but architect-feature cannot run, because foundry-python is not loaded, say so
   in the report and the stage 02 row, and do not imitate it. Where there is no such block, say
   "no Python standards declared" in the report, and go on.
9. **The summary, at tiers M and L** (rule 11). The technical lead reads the spec at the plan
   approval, so `spec.md` starts with `## Summary`, under its title: what will be built, the tier
   and risk with why, each choice made, and anything they must fetch or decide. Write it with
   foundry-productivity's write-for-reader procedure, by name: the source is `intent.md` and the
   rest of `spec.md`; the reader is the technical lead. Where write-for-reader cannot run, because
   foundry-productivity is not loaded or no fresh context can be started from here, keep the
   summary you wrote as a draft, **do not imitate the check**, and write "summary not cold-checked"
   in the stage 02 row, so it is checked before the plan approval is asked for. At tier S, delete
   the section.
10. **Run the contract's *Gate*, record, and commit.** Write the stage 02 row in `RUN.md`: the file,
    the tier, the gate's result, whether the cold check ran, and the date under Done. Then commit
    `02_design/spec.md`, `RUN.md`, and any file step 8 wrote, by explicit path (rule 8): read
    `git status`, stage those paths by name, re-read the staged diff, then commit. Never stage
    broadly. Where a file already held changes this run did not write, stop and ask.
11. **Report** in plain words: the path of `spec.md`, the risk and the tier with the rubric row,
    each choice made, whether the cold check ran, and that the next stage is Build, which stops for
    the plan approval at tiers M and L and for any High-risk work.

## What the designer never does

- **Write code or tests.** The spec names what the tests will check; Build writes them.
- **Lower a tier.** A tier rises, never falls, once set; lowering it is the technical lead's
  decision.
- **Make a product owner's decision.** A product question no rule answers becomes a decision
  request in `RUN.md` (rule 7), and the stage stops.

## On stop

Follow the contract's *On stop*. An intent that asks for two things that cannot both be true, or
needs access the project does not have, is a decision request, and the stage waits for its answer.
Work found to be High-risk is set to tier L with the reason, and the stage goes on.
