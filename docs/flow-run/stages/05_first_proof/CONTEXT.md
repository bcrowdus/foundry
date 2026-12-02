# 05_first_proof — one real change carried through the flow

One job: prove phase 1 on real work. The plan's test is "one reo CLI command carried from
`intent.md` to a merged pull request by hand-run stages." Fix in foundry-flow what the proof
breaks.

## Inputs

- `RUN.md`: every stage's row and *Decisions*
- `docs/ai-native-sdlc.md`, *Build order*, phase 1
- `plugins/foundry-flow/`, as stages 01 to 04 left it
- The proof's own record, which Brinn makes in the reo project (step 2)

## Process

1. **The proof plan.** Write `docs/flow-run/proof.md`: which command, in which reo repository,
   Brinn's choice; how to load the plugin from this branch without a release
   (`claude --plugin-dir <path to plugins/foundry-flow>`); which skills to run, in order; and what
   to note at each stage (what the agent asked, what it wrote, where it stopped, any hook that
   fired). Brinn approves it before the proof starts.
2. **The proof.** Brinn runs it in the reo project, or a session there does with him. Stage 02
   (Design) and stage 04 (Test) of the flow are not built yet, so their files are written by hand
   from the templates; that is expected, not a fault.
3. **Record it.** In `RUN.md`: the reo pull request's link, the run folder's path in that
   repository, and each place the flow stopped, failed, or did the wrong thing. No reo content is
   copied into this repository beyond those links and quotes of the faults.
4. **Fix** each fault that is foundry-flow's, one commit each, with a new or changed eval case
   that would have caught it. A fault in reo's own code or setup goes to *Found along the way*.

## Outputs

- `docs/flow-run/proof.md`
- The fix commits and their eval cases
- `RUN.md`, stage 05's row, the proof's links, and the faults found

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0; every eval case, old and new, passes in at least two runs of three.

(Changed 2026-12-01, Brinn: the gate also said "The reo pull request is merged." The proof stopped
after Design and the stage closed on what it found; the full proof moved to stage 10. See `RUN.md`,
*Stage 05 closed early*.)

## Human check

Brinn chooses the command and approves `proof.md` (step 1), runs the proof (step 2), and decides
which faults are foundry-flow's (step 4).

## On stop

The proof shows the flow's shape is wrong, not just a step: for example, the tier rules stop
Brinn more often than the work needs. Write it in `RUN.md` *Decisions* as a question with a
recommendation, and stop the run until Brinn decides. Stages 06 to 09 may change because of it.
