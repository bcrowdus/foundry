# proof — stage 05's plan for carrying one reo change through foundry-flow

**Status:** written 2026-11-15; approved by Brinn on 2026-11-15, with the three answers below.
**Closed 2026-12-01, after Design** (`RUN.md`, *Stage 05 closed early*). The full proof moved to
stage 10, in a test project.

## Summary

The proof carries one small, throwaway reo skill from a one-line request to a merged pull request,
running each foundry-flow stage by hand. The skill lists every brain page marked
`kind: procedure`. reo's real work waits on its CLI, which is not started, so this change is
picked for being small and safe, not for being needed (Brinn, 2026-11-15). Four of the six stages
have no skill yet and are written by hand from the templates. That is expected, not a fault. What
is being tested is whether the built parts — `init-feature-run`, `start-feature`, `capture-intent`,
`plan-build` and the hooks — work on a real project, and what they get wrong.

Brinn answered the three questions before the start on 2026-11-15, each as recommended (below).

## The change

**Changed 2026-11-17 (Brinn).** This section first named a throwaway skill that lists every brain
page marked `kind: procedure`; the old text is kept below. Brinn started the proof with a
monday.com epic of 16 sub-items, and the proof now carries **one of them: "Step 0: pin every
installed package version from Vicki's laptop's working setup, and make Brinn's Mac match"**.
(Corrected the same day: this first named the sub-item that sets up reo's Python CLI with tests;
the run `start-feature` made is for Step 0.) One run covers that sub-item only; the epic is kept as the run's
tracker link. The tier is set at Design and may be L, which adds Brinn's plan approval.

**The first choice, no longer carried:**

- **Request, in Brinn's words:** "a skill that lists from the brain … all kinds that are of a type
  of procedure." It may use reo's brain skills, or read the brain directly.
- **What exists today:** each wiki page starts with a frontmatter block (the settings between the
  two `---` lines at the top), and its `kind:` line says what the page is. 35 pages under
  `brain/wiki/` say `kind: procedure` (counted 2026-11-15, on reo's `feature/reo-cli` checkout).
  There is no `index.md` in `brain/wiki/`; the index is one file per kind at the brain's top
  level, and `brain/procedures.md` is the one for procedures. It is current only as of the last
  digest, which writes it; nobody edits it by hand. Whether
  the new skill reads that list or the pages themselves is for the Plan and Design stages to
  settle, not this plan.
- **What it does not do:** write to the brain, to monday.com, or anywhere else. It only reads.

## Where it runs

- **Repository:** `/Users/bcrowdus/source/repos/reo-claude-automations` (Brinn's choice),
  remote `github.com/bcrowdus/reo-claude-automations`.
- **Branch:** a new branch from `origin/main`, made by the Build stage. The checkout is on
  `feature/reo-cli` now; that branch is left as it is.
- **The run folder:** `feature-run/runs/<date>-<name>/` in reo, named by `start-feature`.

## How foundry-flow is loaded without a release

From the reo checkout, start Claude Code with both plugins taken from this branch:

```bash
claude --plugin-dir /Users/bcrowdus/source/repos/foundry/plugins/foundry-flow \
       --plugin-dir /Users/bcrowdus/source/repos/foundry/plugins/foundry-productivity
```

foundry-flow depends on foundry-productivity, and `--plugin-dir` does not install a dependency, so
both are named (*Stage 02 question* in `RUN.md`: one `--plugin-dir` alone lists no `foundry-flow:`
skill). Before the first stage, confirm the session lists the `foundry-flow:` skills.

## The stages, in order

| # | Stage | How it runs in the proof | Written |
| :-: | :-- | :-- | :-- |
| 1 | Set up | `/foundry-flow:init-feature-run`, saying yes to `FLOW-RULES.md`, the *Verifying your work* section, and the hooks `protect-paths`, `lint-after-edit`, `no-secrets` and `stage-gate` | `feature-run/`, the `## Feature Flow` block in reo's `CLAUDE.md` |
| 2 | Start | `/foundry-flow:start-feature` with the one-line request | `runs/<run>/RUN.md` |
| 3 | 00 Verify | **By hand** from the `verify.md` template: show the skill does not exist yet. `request-verifier` is built in stage 06 | `00_verify/verify.md` |
| 4 | 01 Plan | `/foundry-flow:capture-intent` | `01_plan/intent.md` |
| 5 | 02 Design | **By hand** from the `spec.md` template, setting the tier and risk. `designer` is built in stage 06 | `02_design/spec.md` |
| 6 | 03 Build | `/foundry-flow:plan-build`: the plan first, the plan approval if the tier keeps one, then the skill test first | `03_build/plan.md`, the skill, a pull request |
| 7 | 04 Test | **By hand** from the `evidence.md` template: run the new skill and paste what it printed. `verifier` is built in stage 06 | `04_test/evidence.md` |
| 8 | 05 Deploy | **By hand**: Brinn reviews the pull request, writes the merge approval row in `RUN.md`, and it is merged. `reviewer` and `releaser` are built in stage 07 | the merge approval row, the merge |

The contract names only Design and Test as written by hand; Verify and Deploy are by hand too,
since their agents come in stages 06 and 07.

## What to note at each stage

For each stage, a line in this file's *Record* section, below:

1. **What the agent asked**, and whether the question was needed.
2. **What it wrote**, and the path.
3. **Where it stopped**, and whether the stop was the flow's rule or a fault.
4. **Any hook that fired**: which, on what file, and whether it was right to.
5. **Anything wrong**: a wrong step, a missing step, a wrong file, a rule that got in the way.

Only those notes, the reo pull request's link and the run folder's path come into this repository.
No reo content is copied here beyond quotes of a fault.

## Questions before the start

Answered by Brinn on 2026-11-15: all three as recommended.

1. **Who holds each role in reo's `FLOW-RULES.md`?** The flow names a product owner, a release
   manager and a technical lead. Recommended: Vicki as product owner and release manager, Brinn as
   technical lead, as decided for the plan (`RUN.md`, *Decisions*, *Who stops the flow, and when*).
2. **The production approval.** Vicki's approval before production is locked (rule 5). In reo,
   production means "writes to the PROD boards" (`docs/ai-native-sdlc.md`, *Build order*, phase 3),
   and this skill writes nowhere. Recommended: the proof ends at the merge, and the record notes
   the production stop as not reached, since nothing is released and Deploy's release step is not
   built until stage 07.
3. **The *Verifying your work* commands.** reo has no test suite [not checked beyond its file
   list]. Recommended: let `init-feature-run` look, write "none" where reo has no such check, and
   record what it found.

## Record

Filled in during the proof. The run: `feature-run/runs/2026-11-17-pin-package-versions/` in reo,
for the sub-item "Step 0: pin every installed package version from Vicki's laptop's working setup,
and make Brinn's Mac match" of the epic "Single Python CLI for the tooling". Hooks on:
`protect-paths`, `lint-after-edit`, `no-secrets`, `stage-gate`.

**Set up (`init-feature-run`), 2026-11-17.**
1. Asked: each piece in turn, as the procedure orders.
2. Wrote: the `## Feature Flow` block and the *Verifying your work* section (every command "none")
   in `CLAUDE.md`; `feature-run/CLAUDE.md`, `FLOW-RULES.md`, `runs/.gitkeep`, `tools/`, and the git
   `pre-commit` hook.
3. Stopped: at the end, as it should.
4. Hooks: none fired (the hooks have nothing to run with "none" commands and an edit outside a run).
5. Wrong: **the set-up was left uncommitted, and no stage commits it.** Verify then committed only
   its own files, by path, as it should, so the set-up would be missing from the pull request.
   Brinn's call (2026-11-17): the Verify agent commits the set-up with its own files when the set-up
   is still uncommitted. Fix at step 4.
   Committed by hand afterwards, by path, as reo `91ae805`, on top of Verify's `d45c885`.

**Start (`start-feature`), 2026-11-17.**
1. Asked: given a monday.com epic of 16 sub-items, whether the run covered all of them or one.
2. Wrote: `RUN.md`, quoting the sub-item's title and keeping the epic as its parent.
3. Stopped: at the end, as it should.
4. Hooks: none fired.
5. Wrong: **foundry-flow has no rule for an epic.** The question was the right one to ask, but the
   procedure gave no guidance. For now the flow does features only (`RUN.md`, *Stage 05
   decisions*); Brinn's `start-epic` idea is in *Found along the way*.

**00 Verify, 2026-11-17.** Commit `d45c885` in reo. Verdict: proceed, observed.
1. Asked: nothing.
2. Wrote: `00_verify/verify.md` and the stage 00 row; a contradiction about Vicki's Python version
   under the run's *Found along the way*, not guessed at.
3. Stopped: no; went on with Vicki's laptop out of reach, naming her `pip freeze` as Build's input.
4. Hooks: none refused; the git `pre-commit` hook ran on `d45c885`, passed and printed nothing.
   Checked in the reo session's records, 2026-11-17.
5. Wrong:
   - **The contract does not separate "the claim cannot be checked" from "a later stage needs
     something out of reach".** Its *On stop* says to stay at stage 00 when checking needs
     something out of reach; the agent proceeded because the claim itself was shown. That was the
     right reading, but another agent could stop. Fix at step 4: one sentence in *On stop*.
   - **No `request-verifier` agent exists yet** (stage 06 builds it), so the reo session wrote its
     own prompt for a general agent, and the prompt leaked hints: that Vicki's laptop was out of
     reach, which commands to run, and that the parent item's updates "may hold context". Expected
     at this stage, not a stage 05 fix; stage 06's agent is given only the run folder's path.
   - The claim is three statements, where the contract asks for one testable sentence. Minor;
     left as it stands.

**01 Plan (`capture-intent`), 2026-11-17.** Commit `6b0d4ed` in reo. Gate passed.
1. Asked: what the request left open, one question at a time; answered by Brinn.
2. Wrote: `01_plan/intent.md`, five sections, one open question marked "for Design"; the stage 01
   row. The cold check ran: a fresh writer, then the checker, 7 must-fix items fixed in one round.
3. Stopped: for the product owner to read it; not an approval stop, as the contract says.
4. Hooks: none reported.
5. Wrong:
   - **An open question that needs a person to fetch something has no right label.** The only
     open question, which packages and versions are on Vicki's laptop, is marked "for Design" and
     "nothing is asked of Brinn here". Design cannot answer it either: someone must run a command
     on her laptop. The contract allows only "answered" or "for Design"
     (`01_plan/CONTEXT.md`, *Process* step 5). Same family as Verify's unclear *On stop*: an input
     out of reach is passed forward without an owner.
   - Not a fault: reo's `FLOW-RULES.md` names Brinn as all three roles, his choice at set-up for a
     test (`RUN.md`, *Stage 05 decisions*, 2026-11-17). So "the product owner read it" in the
     stage 01 row means Brinn.

**02 Design, by hand, 2026-11-17.** Commit `395d0c9` in reo. Gate passed. Reviewed 2026-12-01.
1. Asked: nothing; both choices were decided by the choice rubric over its bar.
2. Wrote: `02_design/spec.md` with four objective criteria, Risk Normal, tier L (rubric row 3:
   `requirements.txt` counted as deploy configuration; row 5 also seemed to fit, and the higher
   tier won, as the rubric says); a section *Input Brinn fetches before Build* naming the two files
   from Vicki's laptop, who fetches them and where they go.
3. Stopped: no.
4. Hooks: none reported.
5. Wrong:
   - **The spec template has no `## Summary`, though rule 11 needs one.** At tiers M and L the
     technical lead reads the spec at the plan approval, so rule 11 wants a summary written for him
     and cold-checked. The agent added one from rule 11 and marked it not yet checked. Neither the
     Design contract nor `templates/stage-files/spec.md` mentions it; `design-spec`, built in stage
     06, would follow the template. Fixed in this stage, in the template.
   - The section naming the input to fetch is the shape the Verify and Plan fault needed: the
     input, who fetches it, where it goes, and the stage that needs it.

**Why the proof stopped.** Brinn, 2026-12-01: Vicki's `pip freeze` was a bad source for the pins.
The intent, the spec, its criteria and its tier all rest on it, so Build could not start as
designed. Rather than send the run back to Plan, Brinn closed stage 05 on what was found and moved
the full proof to stage 10, in a test project.
