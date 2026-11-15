# Plain language

## The standard

A reader who has not opened the code should understand what will change and why. They do not need enough detail to implement it.

- State one idea per sentence. Split sentences that hide several conditions or outcomes.
- Name who performs an action or experiences an outcome. Avoid passive wording that hides the actor.
- Define a domain term briefly when it first appears, or use the project's `CONTEXT.md` definition when one exists.
- Do not stack internal names, function names, or implementation concepts in the Story. Explain the behavior first.
- Use one term for one thing. Do not switch between synonyms that imply different meanings.
- Avoid words that name parts of a document from an editor's point of view (prose, copy, cadence,
  boilerplate, scaffolding, narrative). They read as ordinary English, so nothing flags them, but
  they only mean something to someone who edits text for a living. Say the concrete thing instead.
  "Prose" needs its own treatment — it means four different things, listed below.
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
| prose | four different things — see below |
| copy | the words on the page |
| boilerplate | text repeated unchanged everywhere it appears |
| scaffolding | the empty structure, before anything fills it |
| cadence | how often it happens |
| narrative | the explanation, in sentences |
| terse / verbose | shorter / longer and fuller |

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

### "Prose" has no single replacement

It means whatever it is being contrasted with, which is why substituting one phrase for it
everywhere produces nonsense. Work out the contrast first, then name the thing:

| Contrasted with | Say |
|---|---|
| frontmatter, filenames, table cells | the page body, the sentences on the page |
| structure a tool generated | the wording a person wrote, curated wording |
| code that runs | the instruction text, a skill's instructions |
| something a command enforces | stated in words only, asserted, not checked |

All four of those were live in one plugin's ruleset at the same time, which is what makes a
find-and-replace the wrong tool for this particular word.

---

## Scope

Two tiers, and they reach different distances.

**The vocabulary standard applies to everything Foundry publishes** — plugin rulesets, skill
instructions, templates, migrations, guides, and the design documents under `docs/`. That is the
Common Offenders table, the writing-trade rule above it, and the four-way split for "prose". It
binds whoever edits a file. Its source is in the repository's `shared/` folder, and each plugin that
writes for a reader carries a byte-identical copy, so a running skill reads its own plugin's copy.

**The plain-language requirement applies to the Story only.** Everything else here — one idea per
sentence, name the actor, define a domain term once, keep the technical detail — owns how the Story
in a work item is written for the Product Owner, and applies to the Story section that foundry-sdlc's
`work-items.md` describes. It does not simplify the technical plan, code comments, test names, or
other engineering material.

## Change log

| Date | Change |
|---|---|
| 2026-11-15 | Moved from `foundry-sdlc`'s `docs/sdlc/` to the repository's `shared/` folder, copied into each plugin that carries it. *Scope* previously said the standard "binds whoever edits a file, never a running skill … cited from the repository root rather than reached at runtime", and linked `work-items.md` beside it. Both stopped being true with the move: a running skill now reads its plugin's copy, and a link that resolves in one copy's folder breaks in another's. |
