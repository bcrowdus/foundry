# Stage 00 — Verify

**Purpose.** Show, with evidence, that a request is real and still needed before anyone plans it: a
bug happens, a feature does not already exist, and the work does not collide with work already
under way. The playbook starts at Plan; this stage is added from the `dts7x-tooling` project's
issue pipeline, where verify and triage run before any plan (Brinn, 2026-11-15).

**Who does what.**

- A person starts the run. Starting it is the decision that the work is wanted now; a request that
  is never started is not being done. Nothing in this stage asks that question again.
- The `request-verifier` agent runs in a context that did not write the request, and checks the
  claim, not the argument for it:
  - a bug: it reproduces it, and writes the command or steps and what they returned;
  - a feature: it shows the feature is absent, by running the nearest command or searching the code
    and docs;
  - every request: it looks for an open run, or a recent change, that touches the same thing.
- It marks what it found observed, reproduced or reasoned ([RULES.md](../../RULES.md) rule 10).

**The file it writes.** `verify.md` in the feature's run folder: the claim restated as one testable
sentence, what was run or read and what it showed, and one verdict.

| Verdict | Where the run goes | Stops for a person |
| :-- | :-- | :-- |
| **Proceed**: the bug reproduces, or the feature is absent, and nothing conflicts | Straight on to Plan | No |
| **Closed**: not a bug, already exists, or already fixed | The run ends, with its evidence. Whoever asked reads the summary afterwards; nothing waits on it. New evidence reopens it | No |
| **Parked**: shown only by reading, with no run that shows it | The run waits until a real run shows the fault | No |
| **Needs a decision**: it conflicts with other work, or a question no rule answers decides it | A decision request (rule 7) | Yes |

**Its gate.** `verify.md` is committed with a verdict and the evidence behind it, and the run's
`RUN.md` records the verdict. The first run's Verify also commits the workspace's set-up, which
`init-feature-run` leaves uncommitted. A closed or parked run carries a `## Summary` for the person who asked
(rule 11).
