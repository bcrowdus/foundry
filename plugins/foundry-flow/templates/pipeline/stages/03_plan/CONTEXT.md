# 03_plan: write the plan and draft the decisions

One job: write the `plan.md` Build follows, and draft the decision records while the reasons are
fresh.

## Inputs

- This drop: `intent.md`, `spec.md` if any.
- Every drop: `../../CONTEXT.md`, `../../FLOW-RULES.md`, `references/plan.md`,
  `references/decision-record.md`.

## Process

1. `status: Planning`.
2. Write `plan.md` from the template: files, order of commits, the tests that prove it, the
   riskiest step, risks, options turned down.
3. **Decisions.** For each decision that is hard to reverse, would surprise a reader, or chose
   between real alternatives, write a record from the template with `status: proposed`, in the
   decision records folder (`flow.json` `decision_records`), with the next free number. Put the
   numbers in `adr:`. With none, write `adr: none, because ...`.
4. `status: Planned`; run the check.

## Human check

Ask the person, word for word, and wait for the answer:

> Do you want a Playbook audit before Build? (yes / no)

Never skip the question, answer it, or start the audit without a yes. Record the answer in `audit:`.
On a yes, ask the person to start the audit (the `playbook-audit` procedure) and wait; they read its
report before saying yes to Build.

The person accepts the plan and the proposed records. Then `stages/04_build`.
