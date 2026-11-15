# Triage rubric

Read at Design, once `intent.md` is accepted, to set the work's tier: S, M or L. The tier decides
which approvals the work keeps ([RULES.md](../RULES.md) rule 4). **Walk the rows in order; the first
row that matches decides.** One reader applies it, the `designer` agent, and writes the deciding
row's number and the reason in the run's `RUN.md`. The technical lead may change the tier.

| # | When the work… | Tier |
|---|---|---|
| 1 | Is High-risk under rule 3, in whole or in one step | L |
| 2 | Needs a choice between options that no recorded rule answers, and the [choice rubric](choice-rubric.md) does not decide it | L |
| 3 | Touches a live write path (production data, a payment, a message sent outside), access or authentication, a guardrail or hook, the deploy configuration, or an interface other people or programs depend on (command names, options, exit codes, an API's fields) | L |
| 4 | Adds behaviour a user can see, adds a command or endpoint, or changes more than one module | M |
| 5 | Is small and mechanical, adds no behaviour a user can see, and a test can show it | S |

**No row fits, or two seem to:** take the higher tier. The rule is to pick the higher tier when
unsure (rule 4), so a doubt never lowers the approvals a piece of work keeps.

**Why the order matters.** A design choice that is also small is still a design choice: row 2 comes
before row 5. A change to a guardrail is tier L however few lines it is, because a broken guardrail
fails silently: the tests still pass.

**A tier can rise, never fall, once set.** Work found to be High-risk part way through becomes tier
L, and any approval the new tier keeps that has not happened yet is asked for before the next stage
starts. Lowering a tier is the technical lead's decision, recorded in `RUN.md` with the reason.
