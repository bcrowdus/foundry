# Implementation plan — voice, gap sheets, and interview capture

**Status:** ready to implement. Written 2026-08-21.
**Source spec:** [brain-interview-and-gaps.md](brain-interview-and-gaps.md) — read it first for the
evidence behind each feature. This file is the build order and the exact edits; it does not repeat
the argument.
**Scope:** the `brain/` component and `.claude-plugin/manifest.json`. No SDLC or Python changes.

## What changed from the spec

> **Correction, 2026-08-24:** rule 23 is no longer reserved, and Feature D is no longer
> deferred. [brain-page-kinds.md](brain-page-kinds.md) spent rule 23 on per-kind derived
> indexes — which is what Feature D was held open for. Row 1 of the table below deferred it and reserved rule 23 for it,
> asking that it be revisited when a second project wanted a derived page. That project turned out
> to be page kinds. The row was true when written.

| # | Decision | Reason |
|---|---|---|
| 1 | **Feature D (declared derived pages) is deferred, not implemented.** | It generalizes a kernel concept from one instance. Rule 12 — structure earns its existence — is the spec's own argument for restraint elsewhere; it applies to concepts as well as folders. Revisit when a second project wants a derived page. Rule number 23 stays reserved for it. |
| 2 | **The template keeps `Who the human is` and adds two fields beside it**, rather than renaming it to `Whose knowledge this is`. | `prompts/digest.md` reads that field *by name*, and every brain already initialized carries the old wording. A rename is a migration with no payoff; widening the existing field's bracketed guidance gets the team case for free. |
| 3 | **Rule 22 is rewritten to name a behaviour.** | As drafted — "treat every curated claim's basis as carrying the full weight" — nothing observable changes, so nothing can fail it. The version below names the exact line two skills must print. |
| 4 | **Rule 20 gains a bar for what is worth marking.** | Nothing in the draft stops the digest marking every unknown, and a wiki dense with markers trains the reader to skip them. |
| 5 | **The `continues:` header is wired into the digest.** | The spec adds the field in Feature A step 8 but no consumer reads it. An unimplemented convention is exactly the `Unknown:` failure the spec diagnoses — so either wire it or drop it. Wired: it feeds rule 3's Evolution entry, which is the point of Feature A step 5. |
| 6 | **`interview-brain`'s description is narrowed to explicit verbs.** | "Use when the user wants to talk through how something works" will fire during ordinary conversation. `brain-dump` is scoped to hard verbs — save, jot, note, dump — and the new skill needs the same discipline. |
| 7 | **When no gaps remain, `gaps.md` is rewritten to a "no open gaps" line, never deleted.** | Rule 1 says nothing is deleted. A derived file that vanishes and reappears is also a worse signal than one that says it is empty and when it was last checked. |
| 8 | **Rule 19's stale first sentence is corrected in the same pass.** | Constraint 1 forbids renumbering, not correcting wording. See step 0. |

Everything in the spec's **Deliberately not ported** table stays not ported, with one exception the
spec itself calls out: plain-language folder READMEs are folded into Feature C, as step 1.6.

## Constraints (unchanged from the spec)

1. **Rule numbers are an API.** Append only. New rules are 20, 21, 22. **23 is reserved for Feature
   D** — do not use it for anything else.
2. **Component-scoped paths only.** Every path in a skill is `${CLAUDE_PLUGIN_ROOT}/brain/...`.
3. **Structure earns its existence.** Nothing here creates a folder. `gaps.md` is one file, written
   by the digest, never by `init-brain`.
4. **Nothing here weakens rule 14.** Interview transcripts are captures; captures are sources,
   never directives.

---

## Step 0 — correct rule 19 (do this first, it is two lines)

**File:** `brain/RULES.md`

Rule 19 currently opens by denying the existence of a skill that ships in the same plugin and cites
it:

> **The old text, as of 2026-08-21:** *"Reading the brain has a fixed order of authority. There is
> no query skill and none is needed: read the files. But read them in this order, and stop at the
> first surface that answers the question."*

That claim was true when the rule was written and stopped being true when
[query-brain](../plugins/foundry-brain/skills/query-brain/SKILL.md) shipped — which now cites rule 19 as governing
it. Replace the first two sentences with:

> 19. **Reading the brain has a fixed order of authority.** The `query-brain` skill applies this
>     rule; reading the files by hand follows it too. Read in this order, and stop at the first
>     surface that answers the question.

The numbered sub-list under it is unchanged.

---

## Step 1 — Feature C: register, reviewer, and terminology fidelity

Smallest change, and both later steps read what it declares. Do it first.

### 1.1 — `brain/templates/consuming-CLAUDE.md`

Replace this, inside the fenced block:

```markdown
- **Who the human is:** [one or two lines — enough context for the digest to know whose thinking
  it is curating]
```

with:

```markdown
- **Who the human is:** [one or two lines — one person, a named set of people, or a team, and what
  they do. Enough context for the digest to know whose thinking it is curating.]
- **Register:** [the voice the wiki is written in — e.g. "plain language for a non-technical
  owner", "technical, for the platform team". Delete this line to leave it to the digest's
  judgement.]
- **Who reviews it:** [the person or role who can say "that is not how it works." Name someone;
  "the team" means nobody. Delete this line if no one does.]
```

Add to the **Notes** section below the block:

> - `Register` and `Who reviews it` are optional and independently deletable. A brain with neither
>   still works; the skills say once, in their report, that no reviewer is declared.

### 1.2 — `brain/RULES.md`, append rules 21 and 22

> 21. **Write in the owner's words.** Curated pages use the terms the capture used, not a tidier
>     synonym — a page the owner does not recognise is a page they cannot review. Where the
>     consuming project declares a register, match it. Where two contributors use different terms
>     for the same thing, record both and attribute each rather than normalizing one away: that
>     disagreement is knowledge, and flattening it destroys the only evidence it exists.
>
> 22. **Say when a brain has no named reviewer.** The consuming project declares who can say "that
>     is not how it works." Where it declares no one, `review-brain` and `query-brain` state once
>     in their report that no reviewer is declared and provenance is the only check. An unreviewed
>     brain is not a wrong brain; it is a brain whose claims rest entirely on rule 5.

### 1.3 — `brain/prompts/digest.md`

Add to the working-summary bullet list, after the *"Note each curated claim's basis"* bullet:

```markdown
- Write in the terms the capture used, not a tidier synonym. Where the consuming project's
  `CLAUDE.md` declares a **Register**, match it. Where two captures use different words for the
  same thing, record both with who said each — that is a disagreement worth keeping, not an
  inconsistency to normalize away.
```

### 1.4 — `brain/skills/init-brain/SKILL.md`

Four edits. This is the largest single-file change in Feature C — see
[Does this affect `init-brain`?](#does-this-affect-init-brain) below for why.

- **Step 1 (refuse to re-initialize)** — extend the gap-filling path. After *"offer to fill only
  the gaps"*, add: *"An existing declaration missing `Register` or `Who reviews it` is a gap of
  this kind: offer to add those two lines and nothing else."* This is the migration path for every
  brain initialized before this change.
- **Step 5 (write the `CLAUDE.md` block)** — add: *"Infer **Register** from the project (a
  source-code repo read by its developers is technical; a repo that exists to hold one person's
  business knowledge is plain language) and say why. Ask only where it is genuinely ambiguous, and
  ask for register and reviewer together in a single question. Where the human names no reviewer,
  delete the line rather than writing 'the team'."*
- **New step 6, renumbering the current 6–8 to 7–9** — plain-language folder READMEs, gated on
  register:

  > 6. **Where the declared register is plain language for a non-technical reader, write a
  >    one-paragraph `README.md` in `raw/` and `wiki/`** saying what the folder is for in that
  >    register — `raw/` is where anything gets dropped and nothing is organized; `wiki/` is the
  >    tidied version the digest writes. Skip this entirely for a technical register: a developer
  >    does not need it, and an unread README is one more file to keep true.

- **Final step (report)** — change *"capture with `brain-dump`, fold in with `digest-brain`"* to
  *"capture with `brain-dump` or `interview-brain`, fold in with `digest-brain`"*. Do this in step
  3 of this plan, with the skill it names, not before.

### 1.5 — `brain/skills/review-brain/SKILL.md` and `brain/skills/query-brain/SKILL.md`

Rule 22's observable behaviour. In `review-brain` step 4 (report findings) and `query-brain`'s
**Output** section, add:

```markdown
Where the consuming project declares no reviewer, say so once: "No reviewer is declared for this
brain — every claim below rests on its stated basis and nothing has checked it against reality."
Once per report, not once per finding.
```

### 1.6 — verification for step 1

1. A brain whose `CLAUDE.md` has no `Register` line still digests without asking a question.
2. `init-brain` over an existing brain missing the two new lines offers to add exactly those two.
3. `review-brain` on a brain with no declared reviewer prints the sentence once, not per finding.

---

## Step 2 — Feature B: gap markers and the derived gap sheet

### 2.1 — `brain/RULES.md`, append rule 20

> 20. **Record what is missing, not only what is known.** Where curation reveals a gap whose
>     absence would change what someone does — a step nobody has described, an open question with
>     consequences — mark it on the page itself:
>     `*(Gap: <what is unknown> — askable | in-the-doing | blocked: <event>)*`. Do not mark every
>     unknown; a page dense with markers teaches the reader to skip them. The digest regenerates
>     `<brain-root>/gaps.md` from those markers — derived, never hand-maintained, and a gap leaves
>     the sheet by being answered on its own page. The three kinds matter: `askable` is answerable
>     from memory, `in-the-doing` only while the work is happening, `blocked` waits on an event
>     that has not occurred. Asking the wrong kind produces a confident wrong answer or, repeated,
>     makes capture feel like interrogation. Rule 8 binds the sheet like any other page.

### 2.2 — `brain/prompts/digest.md`

Two additions.

**During curation** — add after the *"When uncertain, note it inside the entry"* bullet:

```markdown
- Where curating reveals something missing whose absence would change what someone does, mark it on
  the page: `*(Gap: <what is unknown> — askable | in-the-doing | blocked: <event>)*`. This is not
  rule 9's uncertainty note — that marks a claim that is written and may be wrong; a gap marks a
  claim that is not there at all. Mark sparingly.
```

**As a tail step** — a new section after the archive-move bullet and before the commit bullet:

```markdown
- **Regenerate the gap sheet.** After every page is merged and every processed file archived,
  search `<brain-root>/wiki/` and `<brain-root>/projects/` for `(Gap:` markers and rewrite
  `<brain-root>/gaps.md` from what you find — wholly regenerated, never merged into, never
  hand-edited. Group by the three kinds, and give each entry its text and a relative link to the
  page it came from. Where no marker exists anywhere, write a single line — `No open gaps as of
  YYYY-MM-DD.` — rather than deleting the file (rule 1). Where none exists and no `gaps.md` exists
  either, create nothing (rule 12). No secrets in it, same as any page (rule 8).
```

The position matters: the sheet must be regenerated **after** the merges, so it reflects the final
page state, and **before** the commit, so it lands in the same commit as the pages it derives from.

### 2.3 — `brain/skills/digest-brain/SKILL.md`

- **Step 4** — append: *"Where curation reveals a consequential gap, mark it in place with
  `*(Gap: … — askable | in-the-doing | blocked: <event>)*` (rule 20). Sparingly."*
- **New step 7, renumbering current 7–8 to 8–9:**

  > 7. **Regenerate `<brain-root>/gaps.md`** from every `(Gap:` marker in `wiki/` and `projects/`,
  >    grouped `askable` / `in-the-doing` / `blocked`, each entry linking the page it came from.
  >    Wholly rewritten each digest — it is derived, never hand-maintained. Where no markers exist,
  >    write `No open gaps as of YYYY-MM-DD.` if the file exists, and create nothing if it does not.

- **Final report step** — add *"and how many gaps the sheet now carries, by kind"* to the list of
  things reported.

### 2.4 — `brain/skills/validate-brain/SKILL.md`

New check as step 6, renumbering the report step to 7:

> 6. **Check the gap sheet against the pages.** Report as a warning: `(Gap:` markers present in
>    `wiki/` or `projects/` but no `gaps.md`; a `gaps.md` entry naming a page that no longer
>    carries that marker (a stale, likely hand-edited sheet); or a marker whose kind is not one of
>    `askable`, `in-the-doing`, `blocked`. A brain with no markers and no `gaps.md` is valid, not
>    broken — say nothing. Report only; never regenerate the sheet, which is `digest-brain`'s job.

This check is the safety net for the whole feature: it is what catches a digest that skipped its
tail step, which is the failure mode this design is most exposed to.

### 2.5 — `brain/skills/review-brain/SKILL.md`

Extend the **Open loops** category in step 2:

```markdown
  - **Open loops:** an explicitly unresolved question, placeholder, or project next decision has
    supporting material available but has not been revisited — including a `blocked` gap marker
    whose blocking event now appears in newer material, which means it is askable and nobody
    noticed.
```

### 2.6 — `brain/skills/query-brain/SKILL.md`

One clause, in the **Order of authority** section, so the sheet never gets quoted as knowledge:

```markdown
`<brain-root>/gaps.md` is not an answer surface. It is derived from the wiki's gap markers and
records what the brain does not know; cite the page, not the sheet.
```

### 2.7 — `brain/README.md`

The **Folders** table becomes **Folders and files**, with a row:

```markdown
| `gaps.md` | A file, not a folder. What the brain knows it is missing, derived by the digest from `(Gap: …)` markers in the pages. Regenerated every digest; never hand-edited — a gap leaves the sheet by being answered on its own page. Absent until the first gap exists. |
```

### 2.8 — verification for step 2

1. On a scratch brain: two captures that leave an obvious hole → digest → `gaps.md` exists with the
   right kind assigned.
2. Answer one gap in a third capture → digest → that gap is absent from the regenerated sheet and
   the marker is gone from its page.
3. Hand-edit `gaps.md` to name a page that no longer carries the marker → `validate-brain` reports
   it stale and changes nothing.
4. A brain with no markers and no `gaps.md` → `validate-brain` says nothing about gaps.

---

## Step 3 — Feature A: `interview-brain`

### 3.1 — `brain/skills/interview-brain/SKILL.md` (new file)

Frontmatter — note the narrowed description:

```yaml
---
name: interview-brain
description: Capture knowledge nobody has written down by interviewing the person who holds it, one question at a time, resumable across short sessions. Use when the user says to interview them, asks to be walked through telling you how something works, says "let me explain how X works" or "let me tell you about X", or wants to add to or correct something they described in an earlier session.
argument-hint: [topic to start with]
---
```

Model-invocable, like `brain-dump`: it only ever creates a file in `raw/`.

Body, in order — this is the spec's behaviour list with the register clause moved to the top and
step 8's header wired to a consumer:

1. **Orient before opening your mouth.** Read the consuming project's `CLAUDE.md` for
   `<brain-root>` and the declared **Register** — the whole interview is conducted in that
   register. Then read the file listing of `raw/` and `archive/`, `gaps.md` where it exists, and
   skim the most-related wiki pages. Never open with a blank page.
2. **Open with three doors, not a question:** resume where the last session stopped, naming the
   spot; revisit something already covered; or start something new, offering two or three concrete
   topics drawn from the `askable` group of `gaps.md`. `$ARGUMENTS`, where supplied, is the third
   door pre-answered — go straight to it. Never suggest a `blocked` gap.
3. **One question at a time.** Short, plain, concrete. Follow their lead when they jump around; the
   digest merges by topic, so order does not matter (rule 11).
4. **Ask for specifics** — a real instance, a real name, roughly when. Specifics are what make a
   curated claim checkable later. Rule 8 still binds: a credential that comes up is recorded as
   `(credential omitted)` and nothing more.
5. **When they describe doing something differently than before, do not challenge it — ask what
   changed.** The *why* behind a change is what turns rule 3's Evolution entry from a diff into
   knowledge.
6. **Short sessions are a success.** Ten minutes is a session. When they wind down, stop. Never
   push for completeness; the next session picks up the thread.
7. **Accept material mid-session.** Pasted text becomes its own dated capture noting where it came
   from. A file already on disk is copied in, never moved. Anything sensitive, or that they flag as
   private, goes to `raw/local/` — and say so plainly at the time.
8. **Write one capture at the end**, `<brain-root>/raw/YYYY-MM-DD-<topic>.md`, opening with these
   header lines and then their account in their own words, lightly cleaned:

   ```markdown
   date: YYYY-MM-DD
   told-by: <who>
   topic: <short kebab-case topic>
   continues: <relative path to the raw or archive file this revises or extends, or omit>
   ```

   Anything you inferred rather than heard is marked as an inference (rule 5). Use `continues:`
   only for a real revision or extension of an earlier session — the digest treats it as drift.
9. **Close honestly.** Say what was captured in a sentence, and that they can add to or correct any
   of it later — the archive keeps every version, so nothing is locked in. Do not promise that the
   interview changes anything downstream; capture is not a work-intake channel.
10. **Do not digest.** Same boundary as `brain-dump`.

### 3.2 — wire `continues:` into the digest

Without this the header is decoration. **`brain/prompts/digest.md`**, added to the working summary
near the Evolution bullet:

```markdown
- Where a capture carries a `continues:` header, read the file it names before merging. What the
  new capture says differently is drift, not a correction: keep the earlier position and add the
  dated `## Evolution` line (rule 3). Where the capture says what changed and why, that *why* is
  the entry — a diff is not knowledge.
```

Mirror it in **`brain/skills/digest-brain/SKILL.md`** step 4 as one sentence.

### 3.3 — registration

- **`.claude-plugin/manifest.json`** — add `"interview-brain"` to the `brain` component's `skills`
  array. Skill names come from the `SKILL.md` frontmatter, not the manifest, so this is inventory,
  not wiring — but `FOUNDRY.md` says to keep it current, and a missing entry is the kind of drift
  that goes unnoticed for a month.
- **`brain/README.md`** — a row in the skills table:

  ```markdown
  | `/foundry:interview-brain [topic]` | Interviews you one question at a time and files the session into `raw/`. Reads `gaps.md` for what to ask. Resumable across sessions. | Yes |
  ```

- **`brain/README.md`, "The loop" section, item 1** — *"Dump anything into `<brain-root>/raw/`"*
  becomes *"Dump anything into `<brain-root>/raw/` — or have `interview-brain` draw it out of you,
  which is the path when the knowledge has never been written down."*
- **`brain/skills/init-brain/SKILL.md`, final report step** — the `brain-dump` / `interview-brain`
  wording from 1.4.

### 3.4 — verification for step 3

1. Two `interview-brain` sessions on a scratch brain, the second declaring `continues:` on the
   first, produce one capture each with correct headers, and neither digests anything.
2. Digest → the second session's differences land as an `## Evolution` entry carrying the *why*,
   not as an overwrite.
3. `interview-brain` with no `gaps.md` present still opens with three doors and does not error.
4. Say "save this note about X" in a session and confirm `brain-dump` fires, not `interview-brain`.

---

## Does this affect `init-brain`?

Yes — in five places, all in step 1 and all in Feature C except the last:

| # | Where | Change |
|---|---|---|
| 1 | Step 5, writing the `CLAUDE.md` block | The template gains `Register` and `Who reviews it`, so `init-brain` must fill or deliberately delete both. Infer first, ask once, ask for both in one question. |
| 2 | Step 1, refuse-to-re-initialize | The gap-filling path becomes the migration route for brains initialized before this change: offer to add exactly the two missing lines. |
| 3 | New step 6 | Plain-language folder READMEs, written only where the declared register asks for them. Skipped silently for a technical register. |
| 4 | Step 3, folder creation | **Explicitly unchanged.** `init-brain` does not create `gaps.md` — rule 12 keeps it absent until the digest has a gap to record. Stated here so nobody adds it. |
| 5 | Final report step | Names `interview-brain` alongside `brain-dump` as a capture path. |

The one that matters most is #2. Without it, every brain that exists today keeps the old
declaration block forever and Features B and C never reach them, because nothing else offers to
rewrite a `CLAUDE.md` the human already owns.

## Does this affect `init-foundry`?

Barely — and that is a property of the existing design, not luck. `init-foundry` step 2 delegates
to `init-brain`, which *"owns the folders, the gitignore line, and the `CLAUDE.md` brain-root
declaration"*. Every Feature C change lands behind that boundary, so `init-foundry` needs no edit
to pick them up.

Two things to be deliberate about:

| # | Concern | Resolution |
|---|---|---|
| 1 | `init-foundry` works hard to minimize questions — it infers defaults and says what it inferred. Feature C adds a question to the flow it delegates into. | **At most one extra question, asked only when register and reviewer are both un-inferable, and asked as one question covering both** (step 1.4). A source-code repo adopting Foundry is a technical register by inference; that is the common case and it costs zero questions. |
| 2 | `init-foundry` infers its defaults from what is already in the project — including an existing brain. | No change needed. `init-brain` does its own inference, and duplicating it in `init-foundry` puts the same judgement in two places. |

### The SDLC-side non-change, recorded so nobody re-proposes it

The five `create-agent` templates each grant a brain-integrated role `foundry:query-brain` and
`foundry:brain-dump`. **`interview-brain` is deliberately not added to any of them**, and
`sdlc/RULES.md` is not amended to name it.

An SDLC role agent is running a work item unattended. `interview-brain` is a human conversation
held one question at a time across short sessions — giving a developer agent the ability to open
one mid-build is a way to derail a ticket, not a way to capture knowledge. The role agents' write
path stays `brain-dump`, which is exactly what it was designed for: one shot, no back-and-forth.
`interview-brain` is invoked by a person, in a session that exists to do the interview.

## Build order

Strictly sequential; each step is independently shippable and leaves the plugin valid.

| # | Step | Depends on | Rough size |
|---|---|---|---|
| 1 | Step 0 — rule 19 correction | — | Two lines |
| 2 | Step 1 — Feature C | Step 0 only by convenience | Template, 2 rules, 4 skills |
| 3 | Step 2 — Feature B | C, for the register the sheet is written in | 1 rule, prompt, 5 skills, README |
| 4 | Step 3 — Feature A | B, for `gaps.md`; C, for register | 1 new skill, prompt, manifest, README |
| 5 | Feature D | Deferred — a second real instance | — |

## Whole-plugin verification

Run after step 3, not between steps.

1. `claude plugin validate /path/to/foundry --strict`.
2. `claude --plugin-dir /path/to/foundry`, then confirm `interview-brain` appears in the skill list
   and the bare name collides with nothing.
3. Grep every changed skill for `${CLAUDE_PLUGIN_ROOT}/` **not** followed by `brain/` — constraint
   2. A bare `${CLAUDE_PLUGIN_ROOT}/RULES.md` reaches Foundry's root ruleset, which has no numbered
   rules, and the skill then proceeds under rules it never read.
4. Grep the whole `brain/` tree for `rule <n>` references and confirm no cited number moved —
   constraint 1. Rules 1–19 keep their meanings; 20, 21, 22 are new; 23 stays unused.
5. Confirm `manifest.json`'s brain `skills` array lists all eight skills.
6. Grep `sdlc/skills/create-agent/templates/` for `interview-brain` — it must return
   nothing. See the SDLC-side non-change above.
7. The per-step verifications in 1.6, 2.8, and 3.4.

## Risks carried into implementation

| # | Risk | Impact | Mitigation |
|---|---|---|---|
| 1 | The digest drops its tail step | `gaps.md` silently stops regenerating — the same dead-convention failure the feature exists to fix, and invisible until someone greps. | `validate-brain`'s check in 2.4 is the detector. Ship it in the same step as the digest change, never after. |
| 2 | Gap markers proliferate | A wiki dense with `*(Gap: …)*` trains the reader to skip them, and the sheet becomes a backlog nobody works. | The bar in rule 20 — mark only where the absence would change what someone does — plus "sparingly" in both digest surfaces. Watch the count in the digest report; a first digest emitting more than a handful means the bar is not landing. |
| 3 | `RULES.md` growth | 19 → 22 rules, and the new ones run longer than rules 1–14. Every skill loads the whole file every invocation. | The rules above are already trimmed against the spec's drafts. Keep rationale in the skills; the kernel states the rule. |
| 4 | `interview-brain` fires when the user wanted `brain-dump` | An unwanted interview is worse than a missed one — it is the failure that makes people stop using the skill. | The narrowed description in 3.1, plus verification 3.4 item 4. |
