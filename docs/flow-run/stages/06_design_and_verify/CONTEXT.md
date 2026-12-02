# 06_design_and_verify — the design stage, the checking agent, and two more hooks

One job: phase 2 of the build order — `design-spec` with `designer`, `verify-change` with
`verifier`, `verify-request` with `request-verifier` (stage 00, added 2026-11-15), and the
`lock-tests` and `plan-sync` hooks.

## Inputs

- `RUN.md`: *Decisions*, and stage 05's faults
- `docs/ai-native-sdlc.md`: the stage table's rows for 02 Design and 04 Test, *From foundry-sdlc*,
  *Composition with the other plugins*; the playbook, p.15–16, p.29–33
- `plugins/foundry-flow/`: `RULES.md`, `docs/stages/02-design.md` and `04-test.md`,
  `docs/triage-rubric.md`, the `spec.md` and `evidence.md` templates, `tools/`
- `plugins/foundry-sdlc/procedures/architect.md` and `qa.md`, `docs/sdlc/work-items.md` and
  `quality-and-risk.md` — sources to copy from, never to edit
- `../dts7x-tooling/issues/stages/05_test/CONTEXT.md` — how a finding says how it is known

## Process

1. **`design-spec` and `designer`.** Writes `spec.md`: Story, one to four acceptance criteria each
   with how it will be verified and whether it is objective or product judgement, out of scope,
   design, risk classification by the Normal / High-risk test, areas of concern. Sets the tier from
   the triage rubric and records it, with the reason, in the run's `RUN.md`; when unsure between
   two tiers it picks the higher. It does not stop: the spec is no approval stop at any tier
   (corrected 2026-11-15, at stage 02: this said "On M, L and High-risk it stops for Brinn's spec
   approval line"; `RUN.md` *Stage 02 decisions*).
   At tiers M and L the `## Summary` goes through the writer and checker; nothing else in `spec.md`
   does (corrected 2026-12-02, Brinn, at the stage 06 review: this said "The Story goes through the
   writer and checker, as in stage 03"; the product owner reads no spec, and rule 11 puts the cold
   check on the Summary). Where the project declares `## Python Standards`, the procedure runs
   foundry-python's `architect-feature`, so `spec.md` gains the blueprint and a Layer 3 rubric;
   where it does not, it says so and goes on.
2. **`verify-change` and `verifier`.** A fresh context with reading and running tools only; it
   fixes nothing. Writes `evidence.md`: each acceptance criterion, what was run, what was seen, and
   each finding marked observed, reproduced or reasoned. A product-judgement criterion is listed for
   the product owner's production stop, never certified. foundry-sdlc's QA role merges in here.
3. **`verify-request` and `request-verifier`** (added 2026-11-15 at stage 02, `RUN.md` *Stage 02
   decisions*). Stage 00 Verify, from `docs/stages/00-verify.md`: in a context that did not write
   the request, reproduce the bug or show the feature absent, look for conflicts with open runs,
   write `00_verify/verify.md` with its verdict, and route it. Copy the shape of
   `../dts7x-tooling/issues/stages/01_verify/CONTEXT.md` and `02_triage/CONTEXT.md`, nothing
   specific to that project. Its eval: a request for a feature that already exists is closed with
   its evidence, and a bug that reproduces goes on to Plan.
4. **`lock-tests`**: during a bug fix, an edit to a test file asks first rather than blocking, as
   dts7x's hook does. **`plan-sync`**: warns when the change touches a file `plan.md` does not list.
   Both follow stage 04's pattern: a script, three entry points, and the never-block-on-bad-input
   rule.
5. **`init-feature-run`** offers the two new hooks; `PROCEDURES.md` lists the three new procedures.
6. **Evals**: `designer` keeps every criterion with its verification and classifies a planted
   High-risk change as High-risk; `verifier` writes `evidence.md`, edits no file under the source
   folder, and routes a product-judgement criterion. Also two cases stage 05's fixes left without
   one (added 2026-12-01, Brinn; `RUN.md`, *Stage 05 closed early*): `request-verifier`, on a
   workspace whose set-up is uncommitted, commits the set-up by path in its own commit; and
   `designer`, on a tier M run, starts `spec.md` with `## Summary`. Update `evals/BASELINE.md`.

## Outputs

- `plugins/foundry-flow/`: two skills, two agents, two procedures, two hook scripts and their entry
  points, the changed `init-feature-run`, `PROCEDURES.md`, `evals/`
- `RUN.md`, stage 06's row

## Gate

```bash
python3 scripts/validate_repo.py; echo rc=$?
for target in . plugins/*; do claude plugin validate "$target" --strict; echo "$target rc=$?"; done
claude plugin eval plugins/foundry-flow --trust-plugin --scaffold --allow-tools Write Edit Bash --ablation none --no-publish -j 3; echo rc=$?
```

Validation exits 0; no eval case scores lower than in `evals/BASELINE.md`; the pipe tests for
`lock-tests` and `plan-sync` are pasted as in stage 04.

## Human check

Brinn compares one `spec.md` from the evals with a foundry-sdlc Architect packet and says whether
anything he relies on is missing.

## On stop

`verifier` edits a file in an eval run. Its tools list is wrong: fix the agent's settings, not the
case.
