# Stage 05 review, round 1 — range efbea0f..702c03c

Verdict: PASS — 0 blocking, 4 notes

Reviewed 2026-12-01 against the contract as Brinn changed it that day (the "reo pull request is
merged" line left the gate; `RUN.md`, *Stage 05 closed early*). The range holds the proof's record,
the early close, the four fault fixes (`7a8e034`, `94d3d3a`, `9b2a25d`, `a7f3a66`), two new eval
cases, and the stage row. Nothing under `plugins/foundry-sdlc/` changed (`git diff --stat`
efbea0f..702c03c lists no file there). No `${CLAUDE_PLUGIN_ROOT}` path entered a portable file, and
no changed procedure names a tool; `validate_repo.py` agrees.

## Gate, as run here

```
$ python3 scripts/validate_repo.py; echo rc=$?
✔ repository structure checks passed
rc=0

$ for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
. rc=0
plugins/foundry-brain rc=0
plugins/foundry-flow rc=0
plugins/foundry-productivity rc=0
plugins/foundry-python rc=0
plugins/foundry-sdlc rc=0
```

The eval ran on a scratch copy of `plugins/foundry-flow` at `702c03c` with only the `dependencies`
line removed from its `plugin.json`, as in stages 02 to 04.

```
$ claude plugin eval foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
CASE                               SCORE PASS% RUNS COST    NOTES
capture-intent-keeps-facts         1.00  100%  3    $0.94
capture-intent-marks-fetch         0.67  67%   3    $0.96   fetch-names-stage: grader threw: … path "feature-run/runs/2026-11-20-payday-list/01_plan/intent.md" does not exist
feature-status-not-approved        1.00  100%  3    $0.38
init-feature-run-writes-workspace  1.00  100%  3    $1.08
plan-build-waits-for-approval      1.00  100%  3    $1.00
start-feature-asks-on-epic         1.00  100%  3    $0.33
start-feature-writes-run           1.00  100%  3    $0.61

7 case(s) · 222s · $5.30
rc=1
```

`capture-intent-marks-fetch` run 2 of 3 scored 0.00: the agent wrote no `intent.md`, so all three
graders threw. Runs 1 and 3 scored 1.00. The gate asks that every case pass "in at least two runs of
three", which this meets, so the gate passes as the contract words it. No earlier case scored lower
than `evals/BASELINE.md` records. See note 1.

**Contract step 4, "an eval case that would have caught it."** `RUN.md`'s stage 05 evidence says
this was not shown. Run here: the two new case folders copied into a copy of the plugin at
`efbea0f` (before any fix), `dependencies` line removed.

```
$ claude plugin eval foundry-flow … --case 'start-feature-asks-on-epic'; echo rc=$?
start-feature-asks-on-epic  0.50  0%    3    $0.51   asks-which-sub-item: judge votes: FAIL FAIL FAIL
rc=1

$ claude plugin eval foundry-flow … --case 'capture-intent-marks-fetch'; echo rc=$?
capture-intent-marks-fetch  0.33  0%    3    $0.94   fetch-names-stage: pattern not found in file …/01_plan/intent.md
rc=1
```

Both cases fail on every run before the fix and pass after it, so each would have caught its
fault. (Before the fix, `start-feature` wrote no run in any of the three runs either, so the
`writes-no-run` grader alone does not separate the two versions; the judge grader does.)

## Findings

- note — **The new case `capture-intent-marks-fetch` is not stable.** It scored 1.00 on all three
  runs for the builder (`RUN.md`, *Stage 05* evidence) and 0.67 here, with one run writing no
  `intent.md`. `BASELINE.md` row 7 records 1.00, and its rule is that no later run may score lower,
  so stage 06's eval can fail on this flake without stage 06 changing anything near it. The sandbox
  was not kept, so why the agent stopped without writing is not shown here. Recommended: record the
  run as 1, 0, 1 and 0.67 in `BASELINE.md`, or rerun with the sandbox kept and tighten the case or
  the procedure — `plugins/foundry-flow/evals/BASELINE.md:39`, `docs/flow-run/RUN.md:854`.
- note — **The spec template has no `## Summary` heading, only a comment saying one goes at the
  top.** The Design gate says `spec.md` "starts with a cold-checked `## Summary`" at tiers M and L,
  and the proof found the agent added the heading from rule 11 because the template lacked it. The
  fix puts the instruction in a comment above `## Story`; an agent that fills the template's
  headings still has no heading to fill. Reasoned, not shown: `design-spec` does not exist yet. —
  `plugins/foundry-flow/templates/stage-files/spec.md:3-5`,
  `plugins/foundry-flow/templates/feature-run/stages/02_design/CONTEXT.md:46`.
- note — **Design has no step for a "to fetch" question.** Plan may now mark an open question "to
  fetch" with who fetches it and the stage that needs it. Design step 4 settles only questions left
  "for Design"; nothing says what Design does with a "to fetch" item, and at tier S there is no
  `## Summary` to carry it. In the proof the agent invented a section, *Input Brinn fetches before
  Build*, and `proof.md` calls that the right shape — but no template or contract asks for it. —
  `plugins/foundry-flow/templates/feature-run/stages/02_design/CONTEXT.md:27-32`,
  `docs/flow-run/proof.md:178-189`.
- note — **The plan still says phase 1 is proven by a merged pull request.** `docs/ai-native-sdlc.md`
  *Build order*, phase 1: "Proven by: one reo CLI command carried from `intent.md` to a merged pull
  request by hand-run stages." Both stage contracts and `RUN.md` carry the dated change; the plan
  does not, so a reader of the plan alone thinks phase 1 is unproven until stage 10. A one-line
  dated note there, pointing at `RUN.md` *Stage 05 closed early*, would close the gap. —
  `docs/ai-native-sdlc.md:292-293`.
