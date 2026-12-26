# 05_test: review the build, then write the proof

One job: review the committed build, fix what is observed, and prove every `## Done when` box.

## Inputs

- This drop: its commits, `intent.md`, `spec.md` if any.
- Every drop: `references/test.md`, `../../CONTEXT.md`, `../../FLOW-RULES.md`.

## Process

1. `status: Testing`; copy `references/test.md` to the drop as `test.md`.
2. Have the change reviewed in a fresh context, one that did not build it, against the spec (or
   intent) and the project's rules. Where `CLAUDE.md` has a `## Python Standards` block and Python
   changed, run that rubric audit too. `FLOW-RULES.md` may name more reviews.
3. Record each finding and its class under `## Reviews`. **Observed** (reproduced): fix it, with a
   test that fails first. **Plausible**: try to reproduce it; if you cannot, the person decides.
   **Theoretical** (needs misuse the controls reject): name the control. **Note**: fix only if one
   line in a file already touched.
4. Review the fixes once more if they changed code. There is no third round: a real bug found then
   goes to the person.
5. **The proof, last.** Commit everything, then run `python3 -m pipelines.flow.tools.proof drop-NNN`. A
   person fills each `manual:` box's `result:` line. Commit it. A later change outside the drop's
   documents makes the proof stale.
6. `status: Tested`; run the check.

## Human check

The person reads the reviews and the proof. The drop waits at Tested for Deploy.
