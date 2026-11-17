# proof — stage 05's plan for carrying one reo change through foundry-flow

**Status:** written 2026-11-15; approved by Brinn on 2026-11-15, with the three answers below.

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
monday.com epic of 16 sub-items, and the proof now carries **one of them: setting up reo's Python
CLI properly, with tests.** One run covers that sub-item only; the epic is kept as the run's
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

Filled in during the proof.
