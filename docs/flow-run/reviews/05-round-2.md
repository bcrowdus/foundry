# Stage 05 review, round 2 — range ce0c221^..3d3fbd5

Verdict: FAIL — 1 blocking, 0 notes

Round 1 had no blocking finding, so this round reads only the lines the five fix commits changed
(`ce0c221`, `9bcb360`, `02cf44a`, `b06d8d2`, `3d3fbd5`): the spec template, the Design contract
and its stage page, `BASELINE.md`, the plan's phase 1 line, and `RUN.md`'s gate evidence. Each of
round 1's four notes is answered where it pointed:

- Note 1: `BASELINE.md` row 7 now records 1, 0, 1 and 0.67, with a note on the unshown cause.
- Note 2: `spec.md` has a `## Summary` heading with a "tier S deletes it" comment.
- Note 3: Design step 5 carries each "to fetch" item into a `## To fetch` table, and the gate asks
  for it or "None."
- Note 4: the plan's phase 1 line carries the dated change.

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

The eval was not re-run here: the fixes change no procedure, skill or eval case, only templates, a
contract, the plan and the baseline record, and no grader reads those. Round 1's run stands.

## Findings

- blocking — **The rerun's eval result is written as a summary, not pasted.** `RUN.md`'s stage 05
  evidence shows the eval command and `rc=0`, but between them one line in the builder's words:
  "capture-intent-marks-fetch: runs 1, 1, 1 (fetch-names-stage, five-headings, marks-to-fetch all
  pass in each)". The eval prints a `CASE SCORE PASS% RUNS COST NOTES` table and per-run grader
  lines; neither is there. `docs/flow-run/AGENTS.md`, *Rules every stage obeys*: "A gate result is a
  command and its exit code, pasted, never a summary of it." This is the only run that shows the
  case passing 1, 1, 1 after the review's 1, 0, 1, and the baseline note leans on it, so it has to be
  the tool's own output. Fix: paste the table and the three runs' grader lines, as the stage 05
  block above it does. — `docs/flow-run/RUN.md:889`, `docs/flow-run/AGENTS.md:92`.
