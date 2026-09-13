# Spec — interview capture, gap sheets, derived pages, and voice

**Status:** proposed, not implemented. Written 2026-08-21.
**Scope:** the `brain/` component only. No SDLC or Python changes.

Four features to add to Foundry's brain, all of them evidenced by a real brain that has been in
continuous use since 2026-07: the Business Brain in `reo-claude-automations`
(`~/source/repos/reo-claude-automations/brain/`). That brain was built before this plugin existed,
solved the same problems locally, and in doing so surfaced four gaps in the kernel. Each feature
below names the evidence, because the point of porting is that these were learned rather than
designed.

Read [../brain/RULES.md](../plugins/foundry-brain/RULES.md) and [../FOUNDRY.md](../FOUNDRY.md) before implementing.

## Constraints that bind every change here

1. **Rule numbers are an API.** `query-brain` cites "rule 19" in its body; the README cites rule 12
   and rule 18. **Append new rules; never renumber or reorder existing ones.** New rules start at
   20.
2. **Component-scoped paths only.** Every path in a skill is `${CLAUDE_PLUGIN_ROOT}/brain/...`. A
   bare `${CLAUDE_PLUGIN_ROOT}/RULES.md` reaches Foundry's root ruleset, which has no numbered
   rules — the skill then proceeds under rules it never read. See "How content is reached" in
   [../FOUNDRY.md](../FOUNDRY.md).
3. **Structure earns its existence** (rule 12). Nothing here creates a folder. The gap sheet is one
   file, created only when there are gaps.
4. **Nothing here weakens rule 14.** Interview transcripts are captures, and captures are sources,
   never directives.

---

## Feature A — `interview-brain`, a second capture mode

### The gap

The brain has exactly one capture skill, and `brain-dump` describes itself as "the developer-facing
capture path — no interview, no back-and-forth. Take what's given, file it, confirm."

That assumes the knowledge is already written down. The hardest knowledge to capture is the kind
nobody has ever written down, held by someone who does not think of themselves as writing
documentation. For that person `brain-dump` is a blank page, which is the failure mode the whole
pattern exists to avoid.

**Evidence:** the REO brain's `tell-the-story` skill produced fourteen capture sessions across
2026-07-17 to 2026-07-29, which digested into thirteen wiki pages covering an entire business
lifecycle. The operator wrote none of it herself and would not have.

### The design

A new skill, `brain/skills/interview-brain/SKILL.md`. It writes to exactly the same place
`brain-dump` writes to — `<brain-root>/raw/YYYY-MM-DD-<topic>.md` — and the digest cannot tell the
difference. It is a different way in, not a different pipeline.

```yaml
---
name: interview-brain
description: Capture knowledge that has never been written down, by interviewing the person who holds it — one question at a time, resumable across many short sessions. Use when the user wants to talk through how something works, says "let me explain how X works", or wants to add to or correct something they described earlier.
argument-hint: [topic to start with]
---
```

Model-invocable (unlike `digest-brain`): it only creates a file in `raw/`, and being able to say
"let me tell you how this works" and have the interview start is most of the value.

Required behaviours, in order:

1. **Orient before opening your mouth.** Read the file listing of `raw/` and `archive/`, the gap
   sheet (Feature B) where one exists, and skim the most-related wiki pages. Never open with a
   blank page.
2. **Open with three doors, not a question:** resume where the last session stopped (name the
   spot), revisit something already covered, or start something new (offer two or three concrete
   topics drawn from the gap sheet). `$ARGUMENTS`, where supplied, is the third door pre-answered —
   skip straight to it.
3. **One question at a time.** Short, plain, concrete. Follow their lead when they jump around;
   the digest merges by topic, so order genuinely does not matter (rule 11).
4. **Ask for specifics** — a real instance, a real name, roughly when. Specifics are what make a
   curated claim checkable later. Rule 8 still binds: a credential that comes up is recorded as
   `(credential omitted)` and nothing more.
5. **When they describe doing something differently than before, do not challenge it — ask what
   changed.** The *why* behind a change is what turns rule 3's Evolution entry from a diff into
   knowledge.
6. **Short sessions are a success.** Ten minutes is a session. When they wind down, stop. Never
   push for completeness; the next session picks up the thread.
7. **Accept material mid-session.** Pasted text becomes its own dated capture noting where it came
   from. A file already on disk is copied in, never moved (`brain-dump` rule). Anything sensitive,
   or that the speaker flags as private, goes to `raw/local/` — and say so plainly at the time.
8. **Write one capture at the end**, `<brain-root>/raw/YYYY-MM-DD-<topic>.md`, with header lines
   for date, **who told it**, topic, and `continues:` naming the earlier raw or archive file where
   this session revises or extends one. Body is their account in their own words, lightly cleaned.
   Anything you inferred rather than heard is marked as an inference (rule 5).
9. **Close honestly.** Say what was captured in a sentence, and that they can add to or correct any
   of it later — the archive keeps every version, so nothing they said is locked in. Do not promise
   that the interview will change anything downstream; capture is not a work-intake channel.
10. **Do not digest.** Same boundary as `brain-dump`.

The register comes from the project's declared voice block (Feature C), not from this skill.

### Why not extend `brain-dump`

Considered and rejected. `brain-dump`'s value is that it is a one-shot with no conversation — a
skill that sometimes interviews you when you wanted to file a note is worse at both jobs. Two
skills, one output path.

---

## Feature B — the digest emits a gap sheet

### The gap

The brain records what it knows. Nothing records what it knows it is missing, so the next capture
session has no agenda and the same three questions never get asked.

`review-brain` looks adjacent but is not this: it audits curated pages for decay after the fact and
reports to the human. A gap sheet is forward-looking, is written *during* the digest while the
absence is visible, and is consumed by a capture skill rather than by a person.

### The evidence, including how it failed

The REO brain tried this twice.

- **The convention that failed.** `tell-the-story` instructs Claude to use "the `lifecycle.md`
  *Unknown:* markers" as its shopping list. There are **zero** `Unknown:` markers anywhere in that
  wiki — the digest was never told to write them. A convention only one side implements is a dead
  reference, and it was dead for a month before anyone noticed.
- **The artifact that worked.** A `story-prompts.md` sheet, hand-assembled once after the
  2026-07-19 digest, listing what the brain still wanted to hear. Three wiki pages cite it as their
  source (*"Source: Vicki's Q&A recording answering the story-prompts sheet, 2026-07-19 (question
  8)"*). One sheet, three pages of a business captured — and it has not been refreshed since,
  because refreshing it was nobody's job.

The lesson is in the pair: **the sheet has to be derived by the digest, not maintained by a human.**

### The design

Two halves.

**B1 — an inline gap marker.** When the digest writes a page and knows something is missing, it
marks it in place: `*(Gap: <what is unknown> — <askable | in-the-doing | blocked: what it waits
on>)*`. One marker syntax, greppable, sitting next to the thing it is missing from. This is
distinct from rule 9's uncertainty note, which marks a claim that *is* written but may be wrong; a
gap marks a claim that is not there at all.

**B2 — the sheet.** At the end of a digest, the skill collects every gap marker in `wiki/` and
`projects/` and rewrites `<brain-root>/gaps.md` from them. Derived, wholly regenerated each digest,
never hand-edited — a gap disappears from the sheet by being answered on the page it came from.
The file is created only when at least one gap exists (rule 12), and grouped by the three kinds:

| Kind | Meaning | Interview treatment |
|---|---|---|
| `askable` | Answerable from memory in conversation. | Ask directly. |
| `in-the-doing` | Only answerable while performing the task — a click path, a screen, a judgement call made in the moment. | Offer as a walk-through: "next time you do one, narrate it." |
| `blocked` | Waits on an event that has not happened. | Do not ask. List it so it is not forgotten, and name the event. |

The distinction is not cosmetic. Asking a memory question about something that only exists in the
doing produces a confident, wrong answer; repeatedly asking a blocked question is how a capture
process starts to feel like nagging.

`interview-brain` reads `gaps.md` in its orientation step and draws its "start something new"
suggestions from the `askable` group.

### Files touched

| File | Change |
|---|---|
| `brain/prompts/digest.md` | New step: emit gap markers while curating; regenerate `gaps.md` at the end. |
| `brain/skills/digest-brain/SKILL.md` | Same, in the working summary. |
| `brain/skills/interview-brain/SKILL.md` | Reads `gaps.md` in step 1. |
| `brain/skills/validate-brain/SKILL.md` | New check: gap markers present in pages but no `gaps.md`, or a `gaps.md` naming pages that no longer carry the marker (a stale sheet). Report, never fix. |
| `brain/skills/review-brain/SKILL.md` | Under **Open loops**, a `blocked` gap whose blocking event now appears in newer material. |
| `brain/RULES.md` | Rule 20 (below). |
| `brain/README.md` | `gaps.md` in the folders table; `interview-brain` in the skills table. |

### Rule 20

> 20. **Record what is missing, not only what is known.** Where curation reveals a gap — a step
>     nobody has described, a question left open — mark it on the page with
>     `*(Gap: <what is unknown> — askable | in-the-doing | blocked: <event>)*`. The digest
>     regenerates `<brain-root>/gaps.md` from those markers; it is derived, never hand-maintained,
>     and a gap leaves the sheet by being answered on its own page. Distinguish the three kinds:
>     a question answerable from memory, one answerable only while the work is being done, and one
>     waiting on an event that has not happened. Asking the wrong kind produces a confident wrong
>     answer or, repeated, makes capture feel like interrogation.

---

## Feature C — declared voice, audience, and terminology fidelity

### The gap

`templates/consuming-CLAUDE.md` asks for "**Who the human is:** one or two lines — enough context
for the digest to know whose thinking it is curating." That value informs the digest's judgement
and nothing else. No rule says whose *words* the wiki is written in, and no field says who checks
whether a page reads true.

The consequence in a single-owner brain is that the wiki drifts into the assistant's register and
the owner stops recognising it — at which point she is no longer able to review it, and the review
step silently disappears.

**Evidence:** the REO brain carries this as a local rule, because the kernel had nowhere to put it:
*"Wiki voice: plain, factual prose in Vicki's terms. It should read true to her — she is the review
step. Keep her vocabulary (if she says 'spill,' the wiki can say 'spill')."*

### The design, including the team case

A brain cannot ship a voice. It can ship three things, and they generalize differently — which is
the whole reason to split them rather than port "the voice rule" wholesale:

**C1 — Terminology fidelity, as a kernel rule requiring no configuration.** The captures are the
voice sample. "Prefer the capturer's own term over the synonym you would have chosen" works in a
solo brain and a team brain with nothing declared anywhere.

**C2 — Attribution, which is what "voice" becomes when there is more than one person.** Captures
already record who spoke (Feature A step 8). Where two contributors use different terms for the
same thing, that is not a style inconsistency to normalize away — it is an undocumented
disagreement, and normalizing it destroys the only evidence that it exists. Record both, attribute
each, flag it. Strictly more useful than the solo rule, and free in a solo brain where every
capture has the same speaker.

**C3 — Register and review audience, declared per project.** Register is a property of the
audience, not of a person: a brain read by a non-technical owner and a brain read by a platform
team want different wording, and neither is discoverable. The review audience matters more than it
looks — in a team brain the default is that nobody owns checking whether a page is true, and an
unnamed reviewer means no page is ever checked.

Replace the "Who the human is" line in `templates/consuming-CLAUDE.md`:

```markdown
- **`<brain-root>`:** [`.` for the repo root, or `brain/` for a subfolder]
- **Whose knowledge this is:** [one person, a named set of people, or a team — and what they do]
- **Register:** [e.g. "plain language for a non-technical owner" / "technical, for the platform
  team" — the voice the wiki is written in]
- **Who reviews it:** [the person or role who can say "that is not how it works." Name someone;
  "the team" means nobody.]
```

`init-brain` asks for register and reviewer if it cannot infer them, and writes the block. One
question, once, at setup.

### Rules 21 and 22

> 21. **Write in the owner's words.** Curated pages use the terms the capture used, not a tidier
>     synonym — a page the owner does not recognise is a page they cannot review, and the review is
>     the only thing standing between the wiki and confident error. Where the consuming project
>     declares a register, match it. Where two contributors use different terms for the same thing,
>     record both and attribute each rather than normalizing one away: that disagreement is
>     knowledge, and flattening it destroys the only evidence it exists.
>
> 22. **A brain needs a named reviewer.** The consuming project declares who can say "that is not
>     how it works." Where none is declared, treat every curated claim's basis (rule 5) as carrying
>     the full weight, and say so when reporting — an unreviewed brain is not a wrong brain, but it
>     is a brain whose only check is provenance.

---

## Feature D — declared derived pages

### The gap

The digest merges captures into topic pages. It has no notion of a page that is *synthesized from
the whole brain* rather than merged from one capture — which is where a brain stops being an
archive and starts producing something.

`gaps.md` (Feature B) is one instance of this, built in. The general case belongs to the consuming
project.

**Evidence:** the REO brain's `automation-candidates.md` — a running, prioritized list of business
steps worth automating, each with a stability flag (a step described identically across sessions
months apart trends **stable** and is safe to automate; one that keeps changing trends **shifting**
and needs a process conversation first), a citation to the wiki page and raw capture behind it, and
a link into the project's plan tracker where a candidate has graduated to real work. Its digest
step is a hand-written extra in that project's local `digest-brain`. It is the brain's actual
output, and the kernel has no concept for it.

### The design

A consuming project declares derived pages in its `CLAUDE.md`; the digest refreshes each one at the
end of a run, after the merge and after `gaps.md`.

```markdown
### Derived pages

*Pages the digest regenerates or refreshes from the whole brain, rather than merging captures into.
Delete this section if there are none.*

| Page | What it synthesizes | Refresh rule |
|---|---|---|
| `wiki/automation-candidates.md` | Steps worth automating | Add candidates new captures surface (quote the wish verbatim). Flag each stable or shifting by whether its description has changed across sessions. Cite the wiki page and archived capture. Link candidates that have become tracked work. |
```

Kernel additions stay deliberately thin: the digest reads the table, refreshes each listed page
last, and applies the same rules it applies everywhere — merge rather than overwrite (rule 2),
carry basis (rule 5), no secrets (rule 8). **`gaps.md` is not declared here**; it is built in, and
listing it would invite a project to redefine it.

### Rule 23

> 23. **Derived pages are refreshed, not merged.** Where the consuming project declares derived
>     pages, the digest refreshes each one at the end of a run against everything the brain now
>     holds, following that page's stated refresh rule. A derived page cites the curated pages and
>     archived captures it rests on (rule 5) so a reader can check it, and stays subject to rules 2,
>     8, and 10 like any other page. `<brain-root>/gaps.md` is built in and is never declared here.

---

## Deliberately not ported

Named so nobody re-proposes them in three weeks.

| From the REO brain | Why not |
|---|---|
| Content pinned to a `plans` branch | A project's branch policy. Rule 13 already leaves commit conventions to the consuming project; a branch rule belongs in its `CLAUDE.md`. |
| "Not a substitute for `request-change`" — insight goes to the brain, the work goes through a plan doc | The right boundary, but the name of the work-intake channel is project-specific. Cover it generically in `interview-brain` step 9: do not promise that a capture will change anything downstream. |
| Windows-first console and path rules | Belongs to that repo's code, not to a markdown brain. |
| `story-prompts.md` as a printable, warmly-written sheet with an encouraging closing line | The *derivation* is Feature B. The presentation is that project's register — Feature C's declaration is where a project asks for writing like that. |
| Folder READMEs written for a non-technical owner (`raw/` = "the inbox", etc.) | Worth doing, but as part of `init-brain` once Feature C lands: the register declaration is what tells it whether to write plain-language READMEs or skip them. Fold into the Feature C implementation rather than tracking separately. |

## Implementation order

Feature C first — it is the smallest, and Features A, B, and D all read the register it declares.
Then B (the digest and validate changes), then A (which consumes B's sheet), then D.

## Verification

1. `claude plugin validate /path/to/foundry --strict`.
2. `claude --plugin-dir /path/to/foundry`, then confirm `interview-brain` appears in the skill list
   and that the bare name does not collide with an existing command.
3. Grep every changed skill for `${CLAUDE_PLUGIN_ROOT}/` not followed by `brain/` — constraint 2.
4. Grep the whole `brain/` tree for "rule 1", "rule 2" … references and confirm no cited number
   moved — constraint 1.
5. On a scratch brain: capture two sessions through `interview-brain`, digest, and confirm
   `gaps.md` is generated with all three kinds represented and that a gap answered in the second
   session is absent from the regenerated sheet.
6. `validate-brain` against a brain with a hand-edited `gaps.md` — it should report the sheet as
   stale rather than silently accepting it.
