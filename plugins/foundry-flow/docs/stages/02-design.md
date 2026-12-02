# Stage 02 — Design

**Purpose.** Decide what will be built and how it will be checked, so the build has a fixed target.
The playbook's design pass, applying the project's policy skills (p.15–16), joined with
foundry-sdlc's Architect packet.

**Who does what.**

- The `designer` agent reads `intent.md`, the project's skills and the code, and writes the spec.
- It classifies the work Normal or High-risk ([RULES.md](../../RULES.md) rule 3) and sets the tier
  from the [triage rubric](../triage-rubric.md), writing the deciding row in `RUN.md` (rule 4).
- A choice between options that no recorded rule answers is scored with the
  [choice rubric](../choice-rubric.md); below its bar it becomes a decision request (rule 7).
- The spec is not an approval stop at any tier. At tiers M and L the technical lead reads it with
  the plan, at the plan approval in Build, and checks both against what the product owner asked for
  in `intent.md`.

**The file it writes.** `spec.md`: the Story in two to four plain sentences; one to four acceptance
criteria, each saying how it will be verified and whether it is objective or product judgement
(rule 6); what is out of scope; the design; the risk classification with its reason; the areas
of concern a reviewer should look at; and each input marked "to fetch" at Verify or Plan, with who
fetches it and the first stage that needs it.

**Its gate.** `spec.md` is committed, and the tier and its reason are written in `RUN.md`. The flow
runs on to Build at every tier.
