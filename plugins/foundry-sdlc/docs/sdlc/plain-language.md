# Plain language

## The standard

A reader who has not opened the code should understand what will change and why. They do not need enough detail to implement it.

- State one idea per sentence. Split sentences that hide several conditions or outcomes.
- Name who performs an action or experiences an outcome. Avoid passive wording that hides the actor.
- Define a domain term briefly when it first appears, or use the project's `CONTEXT.md` definition when one exists.
- Do not stack internal names, function names, or implementation concepts in the Story. Explain the behavior first.
- Use one term for one thing. Do not switch between synonyms that imply different meanings.
- Avoid words whose meaning depends on writing or editing jargon (prose, cadence, boilerplate,
  scaffolding). Say the plain equivalent instead — "as sentences and paragraphs" instead of "prose."
- Prefer the common word over the formal or Latinate synonym: "decided" not "adjudicated," "left
  out" not "excised." A reader should never need a bigger vocabulary than the story requires.

### Common offenders

Not exhaustive — add to it whenever a real word trips up a real reader.

| Formal | Plain |
|---|---|
| adjudicated | decided |
| excised | removed / left out |
| utilize | use |
| leverage | use |
| facilitate | help |
| ascertain | find out |
| commence | start |
| terminate | end |
| mitigate | reduce |
| prose | sentences and paragraphs |

## Keep the technical detail

Plain language does not mean removing precision. The Story says what changes and why; the technical plan and acceptance criteria retain the implementation detail and verification needed by agents.

## Example

**Too technical:**

> `review_is_stale` can mark a review current when it was created with the code change, allowing a resume to validate it.

**Plain language:**

> Fix a bug that can treat a code review as valid even when the reviewer did not see the finished change. This can allow unreviewed work to move forward.

The technical explanation belongs in the plan; it is not lost.

**Jargon that hides in plain sight:**

> Rewrote the response in prose instead of a table for better readability.

**Plain language:**

> Rewrote the response as sentences and paragraphs instead of a table, so it reads more naturally.

The word "prose" is not a domain term, so a domain glossary will not catch it. It is ordinary
writing vocabulary that still assumes the reader edits text for a living. When in doubt, say the
concrete equivalent rather than the label for it.

---

**Scope:** This document owns how the Story in a work item is written for the Product Owner. It applies to the Story section in [work-items.md](work-items.md). It does not simplify the technical plan, code comments, test names, or other engineering material.
