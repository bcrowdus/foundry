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
   decision records folder (`flow.json` `decision_records`), with the next free number. Write the record in plain words: the person is its reader. Put the
   numbers in `adr:`. With none, write `adr: none, because ...`.
4. Where the plan is long enough that the person should read part way through Build, put its
   steps under `### Group` headings and say what they read at the end of each.
5. Write `plan-plain.md`, and rewrite the other plain copies where their originals changed.
   `status: Planned`; run the check.

## Human check

Ask the person, word for word, and wait for the answer:

> Do you want a second check of this plan before Build? A fresh Claude compares the intent, spec and
> plan with the handoff tests in Anthropic's AI-Native SDLC Playbook, and reports any gaps. It's
> worth it for a big or risky change, and you can skip it for a small one. (yes / no)

Never skip the question, answer it, or start the audit without a yes. Record the answer in `audit:`.
On a yes, ask the person to start the audit (the `playbook-audit` procedure) and wait; they read its
report before saying yes to Build.

The person reads `plan-plain.md`, or the plan itself, and the proposed records, and accepts them. Then `stages/04_build`.
