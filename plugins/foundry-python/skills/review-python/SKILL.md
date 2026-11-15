---
name: review-python
description: Advisory Python code review against the standards guides — suggests improvements with before/after code, grouped correctness, design, style, and optional, and says explicitly when code is fine as it stands. Use when the user asks for a code review, feedback, or a second opinion on Python. Not for Pass/Fail merge gating — that is rubric-audit.
---

# Advisory Python Review

The non-blocking half of review: **should this change be improved?** Suggestions with before/after
code, never mandates. If the question is "does this violate a rule already agreed to," that is
[`rubric-audit`](../rubric-audit/SKILL.md) — see the two-modes table in
[${CLAUDE_PLUGIN_ROOT}/RULES.md](${CLAUDE_PLUGIN_ROOT}/RULES.md).

Load [${CLAUDE_PLUGIN_ROOT}/guides/11-code-review.md](${CLAUDE_PLUGIN_ROOT}/guides/11-code-review.md)
before reviewing. It carries the full checklists, the "what NOT to flag" table, and the output
format. This file is the entry point; that guide is the substance.

## Invocation

| Argument | Default when absent |
|---|---|
| `scope` — files, a directory, or a diff | The working-tree diff against the default branch |
| `focus` — an area to weight | None; review the whole scope |

## Steps

1. **Read the diff against its own intent.** A change that does what it set out to do is not
   improved by a request to fix something it merely touched.

2. **Ask, in order, before raising anything:** Is it correct, including on the error paths? Is it
   readable without a walkthrough? Does the feedback give measurable benefit — testability, safety,
   clarity? Would applying it add complexity without a clear payoff?

   **If correct and readable and the benefit is unclear, leave it alone and say so.**

3. **Work the checklists in [guides/11-code-review.md](${CLAUDE_PLUGIN_ROOT}/guides/11-code-review.md)**
   — correctness, then design (including the Code Smells and Construction Checks sections), then
   style. Lead with correctness; never bury a bug under style feedback.

4. **Spend the attention where no tool can help.** Constructor injection and interface-first design
   are the structural judgments a linter cannot make. Formatting, import order, unused names, and
   naming conventions belong to `ruff` and `pyright` — raising them here wastes the one thing review
   is uniquely good at.

5. **Give before/after code for every suggestion.** A suggestion without a concrete pair is not
   actionable.

6. **Write the "Looks Good" section, and be specific in it.** "Clean guard clauses at the top of
   `create_invoice`" teaches more than "nice work." Naming what is right reinforces the pattern as
   effectively as naming what is wrong.

## Output

Use the format at the end of
[guides/11-code-review.md](${CLAUDE_PLUGIN_ROOT}/guides/11-code-review.md): Correctness, Design,
Style, Looks Good — with an Optional tier where a pattern opportunity is worth naming and the call
is the author's.

## Rules

- **Suggest, never mandate.** Frame every point as "consider X, because Y."
- **Say explicitly when correct code merely differs** in style or structure from the guides. That is
  a judgment call, not a defect.
- **Say "leave this as-is"** when a pattern would add complexity without a clear payoff. This is a
  required output, not a courtesy — a review that never says it is not reviewing, it is enforcing.
- **Never block.** Nothing here fails a merge. If something genuinely should, it belongs in a rubric
  and the audit will catch it.
