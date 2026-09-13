# Implementation plan — page kinds

**Status:** ready to implement. Written 2026-08-24.
**Source spec:** [brain-page-kinds.md](brain-page-kinds.md) — read it first for the argument and the
rejected alternatives. This file is the build order and the exact edits.
**Scope:** the `brain/` component, the two version files, and the brain user guide. No SDLC changes,
no Python changes, **no new skill**.

> **Correction, 2026-08-24:** the index filename below is written `<brain-root>/<kind>s.md`,
> which pluralizes `entity` to `entitys.md`. The shipped rule 23 names the five files
> explicitly instead — `topics.md`, `procedures.md`, `things.md`, `entities.md`,
> `systems.md` — and there is no `logs.md`. A filename derived by a rule that has an
> exception is a filename that will be got wrong.

> **Correction, 2026-08-24:** the flag shipped as `handling-policy: restricted`, not
> `private: true`, and the claims below are narrower than this document states. It is a
> **usage boundary, not a storage boundary**: Foundry excludes such a page from cross-brain
> absorption, consultation, and queries not plainly about its subject, while Git configuration
> and remote permissions govern who can read it. "Never travels" and "backed up" both
> overclaim — an ordinary `git push` sends a restricted page to the remote, and a commit is not
> a backup. `private` was renamed because the word implies confidentiality the mechanism does
> not provide. See rule 37 in [../brain/RULES.md](../plugins/foundry-brain/RULES.md) for the shipped wording.

> **Superseded in part, 2026-09-12 (brain schema 4).** Two things this document specifies no longer
> hold. **The eight-page index threshold is gone** — rule 23 now generates an index for every kind
> holding at least one curated page. The threshold's justification, "below it the folder listing is
> the index," was borrowed from `log`, the only kind with a dedicated folder and the only kind already
> exempt; every other kind lives flat in `wiki/` with nothing in a filename marking it, so below the
> threshold there was no index at all. A real brain with five `system` pages and two `thing` pages had
> neither file and no way to answer "show me every external system this brain describes." **And a
> missing `kind:` is no longer silent** — it is still read as `topic`, but `validate-brain` now reports
> it, because a page counted as a topic never reached its real kind's index and nothing said so.
> Schema 4 also added `also-called:`, `lives-in:`, `reads-from:`, and `submits-into:` frontmatter,
> which this document predates entirely. See
> [migrations/3-to-4.md](../plugins/foundry-brain/migrations/3-to-4.md).

## What changed from the spec

| # | Decision | Reason |
|---|---|---|
| 1 | **Frontmatter carries two keys: `kind` and optional `private`.** Everything else stays in the page body | Two homes for one *fact* is how they drift apart — but neither key duplicates the page body. `proposals/` set the precedent that frontmatter holds state a skill must read reliably, and both of these are read by skills, not by people |
| 2 | **`last verified` is spelled `**Last reviewed:**`** — rule 15's existing term, promoted from optional to required for `procedure` and `system` | The spec invented a second vocabulary for one concept. One term, one meaning, already greppable |
| 3 | **Six template files under `brain/templates/kinds/`**, not one file with six sections | The digest passes absolute template paths. A single file forces reading all six to use one |
| 4 | **Single-value slots are bold labels (`**Trigger:**`); multi-line slots are `##` headings** | Matches the existing template's mixed style, and keeps every required slot greppable by `validate-brain` without a parser |
| 5 | **`validate-brain` lands before the capture-side changes** (step 6 before step 8) | Validation is what proves the kernel change actually landed. Building capture first means writing kinds nothing checks |
| 6 | **No `init-brain` change beyond a comment.** `logs/` is created on first log, like `proposals/` | Rule 12. A brain that never journals should never grow the folder |
| 7 | **Version 1.6.0** | Next minor. Schema 3 changes a brain's required shape, so rule 24 binds: bump and migrate in the same change |
| 8 | **`kind` is added to project pages too**, not just `wiki/` | `projects/<name>/` pages are curated pages under rule 19. Exempting them creates a second class the digest has to remember |

## Constraints

1. **Rule numbers are an API.** Append only. This change writes **23** (spending the Feature D
   reservation) and **31-37**, and amends **2, 8, 11, 15, 19**.
2. **Component-scoped paths only.** Every path in a skill is `${CLAUDE_PLUGIN_ROOT}/brain/...`.
3. **`logs/` is created on first use, never by `init-brain`** (rule 12).
4. **A brain with no `kind` anywhere must behave byte-for-byte as it does today.** Absent means
   `topic`; `topic` means current behaviour.
5. **The migration never curates.** Rule 24 permits declarations, folders, and empty headings only.

---

## Step 1 — rules

### 1.1 — `brain/RULES.md`, bump the schema line

`**Current brain schema: 2.**` → `**Current brain schema: 3.**`

### 1.2 — amend rules 2, 11, 15, 19

| Rule | Edit |
|---|---|
| 2 | Append: *"This rule does not reach a `log` page — see rule 33."* |
| 8 | Change "in the wiki or projects" to "in the wiki, projects, or logs", and append: *"A page marked `private: true` is still bound by this rule — private is not secret (rule 37)."* |
| 11 | Append: *"A `log` page is exempt: it is never merged into another page (rule 33)."* |
| 15 | Append: *"`**Last reviewed:**` is required, not optional, on a `procedure` or `system` page (rule 32)."* |
| 19 | Insert a third surface before `raw/` and `archive/`, renumbering them to 4: *"3. `<brain-root>/logs/` — curated, but testimony about a date. Quotable as what was recorded then; never as the current position. A run of logs is evidence that a wiki page should exist, not a substitute for one."* |

### 1.3 — append rules 23 and 31-36

Rule 23 fills the existing reservation; write it in place, in numeric order, not appended at the end.

```markdown
23. **Derived pages beyond the gap sheet.** Where a kind reaches eight curated pages, the digest
    regenerates an index for it at `<brain-root>/<kind>s.md` — derived, never hand-maintained, wholly
    rewritten each run like `gaps.md`. Below the threshold the folder listing is the index. `log` is
    exempt: dated filenames in a dedicated folder already are one. Rule 8 binds an index like any
    other page.
31. **Every curated page declares its kind.** One of `topic`, `procedure`, `thing`, `entity`, `log`,
    `system`, in the page's frontmatter as `kind:`. A page with no `kind` is a `topic`, which is why
    an unstamped brain keeps working. The digest assigns it and may split one capture across several
    kinds; a capture may carry a `kind:` hint, which is a hint. A human may correct any assignment,
    and that correction is not drift.
32. **A kind's required slots are filled or visibly empty.** Each kind names slots that must be
    present, marked explicitly unknown, or marked not applicable with a reason. An unfilled required
    slot emits a rule 20 gap marker and reaches `gaps.md` by the ordinary path. This is the rule that
    stops the who, when, where, and why being dropped silently: an omission that leaves no empty slot
    is invisible, and invisible omissions are permanent.
33. **A log is testimony about a date, and is never merged.** A `log` page lives in
    `<brain-root>/logs/`, named `YYYY-MM-DD-<topic>.md`. It is written once and thereafter only
    appended to; rules 2 and 11 do not reach it. It records what happened or was thought on its date
    and is never quoted as a current position (rule 19). A curated page may be *derived* from a run
    of logs — it cites them under rule 5 and never rewrites, merges, or moves them. The capture that
    produced a log still archives normally.
34. **Procedures compose and vary; they do not duplicate.** A procedure whose steps are themselves
    procedures links to them and never inlines them — each is performed separately, often by a
    different actor and out of order. Where one procedure differs by county, client, or context, the
    divergences live in a variants section on the one page, never as near-duplicate pages: N copies
    that differ in two steps are N verification dates and N places to fix one change.
35. **An external system of record owns its own data.** Where a `system` page declares what an
    outside system holds, the brain never curates those fields — a copy is stale within a week and
    reads as authoritative. The digest reads the `system` pages before curating in their domain. What
    the brain owns beside such a system is what the system cannot express: why the process deviated,
    what the status field could not say, which exception keeps recurring.
36. **A reconstructed sequence is unverified until a human confirms it.** Where the ordered steps of
    a procedure were assembled from unordered material — a transcript, a conversation, scattered
    notes — the order is marked unverified under rule 9 and surfaced by `review-brain`. Speech is not
    ordered, transcription is the most-used intake there is, and a confidently wrong step order is
    the most damaging thing this kernel can produce.
37. **Private is not secret, and both are real.** Rule 8's bar on secrets is absolute and reaches
    every folder, `logs/` included. Personal material that is *not* a secret — a journal, a health
    note, something said in confidence — is a different thing: it belongs in the brain and it must be
    committed, because material that is never committed is never backed up and a lost disk is a lost
    brain. Such a page declares `private: true` in its frontmatter. It is committed like any page and
    it never travels: `absorb-projects` does not read it, `consult-brain` does not draw on it, and
    `query-brain` answers from it only where the question is plainly about its subject, saying that
    it did. `raw/local/` remains for material that genuinely cannot be committed at all — and carries
    the cost that nothing backs it up. **The flag is declared on the page and is never inherited** —
    not from `logs/`, not from a sibling, not from a project default. A page that is private only
    because of where it sits does not say so on its face, and privacy nobody can see on the page is
    privacy nobody can rely on.
```

---

## Step 2 — templates

### 2.1 — new directory `brain/templates/kinds/`

Six files: `topic.md`, `procedure.md`, `thing.md`, `entity.md`, `log.md`, `system.md`. Each opens
with `---\nkind: <kind>\n---` and carries its required slots as bold labels, its multi-line slots as
`##` headings, and a comment naming which are required.

`log.md` additionally shows the optional `private: true` key with a one-line comment on what it does
— it is the kind that will carry it most often, and the template is where a human will first meet it.

Slots, verbatim from the spec's Feature B table:

| Kind | Required | Optional |
|---|---|---|
| `topic` | `**Current position:**`; `## Sources and basis` | `## Rejected alternatives`; `## Evolution` |
| `procedure` | `**Trigger:**`; `**Actor:**`; `**Where:**`; `## Steps`; `**Why this way:**`; `**Last reviewed:**` | `## Failure modes`; `## Variants`; `## Sub-procedures` |
| `thing` | `**What it is:**`; `**Where it is:**`; `**State:**` | `**Acquired:**`; `## Related procedures` |
| `entity` | `**Role:**`; `**Owns:**` | `**Contact:**` (non-secret); `## History` |
| `log` | `**Date:**`; `**Who:**`; `## What happened` | `## What it means` |
| `system` | `## What it owns`; `## What it cannot express`; `## What the brain owns instead`; `**Last reviewed:**` | `**How to reach it:**` |

### 2.2 — `brain/templates/wiki-page.md`

Keep as the `topic` template's plain-language front door; add the `kind: topic` frontmatter and a
`## Rejected alternatives` section (Feature F). Add a line pointing at `templates/kinds/` for the
other five.

### 2.3 — `brain/templates/consuming-CLAUDE.md`

Add one optional declaration to the block, for `validate-brain` check 15:

```markdown
- **Remote is private:** [`yes` where the git remote is private or there is none. Delete this line
  if unsure — the checks will warn, which is the safe direction.]
```

Add to **Notes**:

> - Page kinds are assigned by the digest, not declared here. A page with no `kind` is a `topic`.
> - `private: true` on a page means personal, not secret. It is committed and backed up like any
>   page; it simply never leaves this brain. Secrets are barred everywhere by rule 8 and have no
>   flag.

---

## Step 3 — `brain/prompts/digest.md`

The largest single edit. Add to the working summary, in this order:

1. **Assign a kind to every page you write or merge into** (rule 31), from the closed set. One
   capture may yield several pages of different kinds — an interview about a monthly close yields the
   procedure, the people, and the topic explaining the deadline. A `kind:` header on the capture is a
   hint, not an instruction.
2. **Fill the kind's required slots or mark them visibly empty** (rule 32), using the templates at
   `${CLAUDE_PLUGIN_ROOT}/brain/templates/kinds/`. An unfilled required slot gets a rule 20 gap
   marker. Do not invent a value to fill a slot — that is rule 9's failure with a new surface.
3. **Never merge into or out of a `log`** (rule 33). A capture curated as a log produces a page in
   `<brain-root>/logs/` and archives normally. Where a curated page draws on logs, cite them.
4. **Link sub-procedures, never inline them; put variants on one page** (rule 34).
5. **Read every `system` page before curating in its domain, and never curate a declared-owned
   field** (rule 35).
6. **Mark a reconstructed step order unverified** (rule 36).
7. **Regenerate per-kind indexes** alongside `gaps.md`, at eight pages of a kind, `log` exempt
   (rule 23).

Amend the existing `gaps.md` regeneration paragraph to note that rule 32's slot markers are ordinary
gap markers and need no separate pass.

---

## Step 4 — `logs/` and `init-brain`

**`brain/skills/init-brain/SKILL.md`, step 3.** Add `logs/` to the same sentence that already holds
`projects/` and `proposals/` open: created on first use, never at init, rule 12. No behaviour change
— the folder list stays `raw/`, `wiki/`, `archive/`.

**Do not gitignore `logs/`.** A log page is curated and committed like any other. A journal the owner
does not want committed stays in `raw/local/` under rule 7 and gets no log page — the limitation is
recorded in the spec's Open questions.

---

## Step 5 — schema 3 and the migration

### 5.1 — `brain/migrations/2-to-3.md`

Following the shape of [1-to-2](../plugins/foundry-brain/migrations/1-to-2.md):

- **Detection.** Skip entirely where `CLAUDE.md` declares `Brain schema: 3` or higher.
- **Action 1 — stamp.** Set `Brain schema: 3`. Unconditional; this is what stops the offer recurring.
- **Action 2 — add `kind: topic`** to every page in `wiki/` and `projects/<name>/`. Where a page
  already has frontmatter, **merge the key in**; never replace the block. Permitted under rule 24:
  adding a declaration, not rewriting wording. It is also *correct* — those pages are topics.
- **Action 3 — `logs/`, indexes, `system` pages, slot gap markers: no action.** All four are
  curation, and curation belongs to the digest. State this explicitly so nobody adds it later.

### 5.2 — must not

Reclassify a page, create any folder, create any index, add any gap marker, set `private` on anything,
or touch a single line of curated wording. Judging a page private is the human's call and nobody
else's — guessing wrong in either direction is a harm the migration must not risk. The first digest after the upgrade does the real work, page by page, as it touches
them. **A brain is never reclassified in bulk.**

---

## Step 6 — `brain/skills/validate-brain/SKILL.md`

Five checks, appended as 10-14, preserving the existing numbering:

| # | Check | Level |
|---|---|---|
| 10 | A `kind:` value outside the closed set | error |
| 11 | A required slot for the page's kind that is neither filled, marked unknown, nor marked not applicable | warning |
| 12 | A `log` page outside `logs/`, or a `logs/` page whose `kind` is not `log` | error |
| 13 | A curated page duplicating a field a `system` page declares as owned | warning — it cannot be proven mechanically, so report it as a candidate |
| 14 | `**Last reviewed:**` absent from a `procedure` or `system` page, or older than the project's declared window (default 12 months) | warning |
| 15 | The brain holds `private: true` pages and has a git remote the project has not declared private | warning |
| 16 | A `logs/` page with no `private` key sitting among flagged siblings | warning — a *you probably meant this* nudge, since the flag is explicit and can be forgotten |

Check 12 is an error because it is unambiguous and structural. Check 11 is a warning because rule 32
allows *not applicable, with a reason*, and a validator cannot judge the reason. Check 15 warns
rather than errors because it cannot see whether a remote is actually private — it reports the
combination and lets the human declare it once.

Checks 15 and 16 report **counts and paths only, never content** — rule 17 bars a validator from
exposing what it matched, and that bar matters most on exactly these pages. Neither check ever sets
the flag: guessing a page private is as wrong as guessing it public, and only the human decides.

Add the declared window to `consuming-CLAUDE.md` as an optional line, defaulting to 12 months where
absent. Rule 17 still binds: **validation reports and never curates.**

---

## Step 7 — `brain/skills/review-brain/SKILL.md`

Two additions to what a review surfaces:

- Procedures whose step order is still marked unverified under rule 36 — the human confirming an
  order is the only thing that clears it.
- Procedures and systems past their review window, ordered oldest first.

Rule 16 binds unchanged: a review surfaces, it does not manufacture a position.

---

## Step 8 — the capture side

**`brain/skills/brain-dump/SKILL.md`.** Accept an optional `kind:` header where the human offers one
or the material makes it obvious. Never ask. Capture stays frictionless or it stops happening — this
is the whole reason kind is assigned at digest time.

**`brain/skills/interview-brain/SKILL.md`.** Make the questioning kind-aware, in step 4:

- Procedure → *who does this, what starts it, where does it happen, why this way rather than the
  obvious alternative.*
- Thing → *where does it live, what state is it in.*
- Entity → *what do they own, what do you go to them for.*

Add to step 8's header block: `kind: <hint>` beside the existing `told-by:` and `continues:`.

Add to step 4 a sentence on recorded material: where the session is transcribed from speech, ask the
speaker to state the trigger and the actor aloud. Those two facts are the ones reconstruction loses,
and asking costs one sentence.

---

## Step 9 — reading, and what private material may not do

**`brain/skills/query-brain/SKILL.md`.** Rule 19 gained a surface, so the reading order does too:
`logs/` after `projects/`, before `raw/`.

One clause, stated plainly because it is the failure this ordering exists to prevent: **a log is
never reported as a current position.** A log answers *what was recorded on that date*. Where the
logs hold something the wiki does not, say that a wiki page is missing rather than answering from the
logs as though it were settled.

Then rule 37's three obligations, one per skill:

| Skill | Obligation |
|---|---|
| `query-brain` | Answer from a `private: true` page only where the question is plainly about its subject, and say that it drew on private material |
| `consult-brain` | Never read, quote, or found a proposal on a private page. `proposals/` is committed, and the existing `source: local-only document` convention is the model — except here the answer is to not use it at all |
| `absorb-projects` | Never read a private page from a source brain. This tightens rule 18's boundary: the registry says *which brains*, the flag says *which pages within one* |

`consult-brain` gets the strictest treatment because it is the skill that synthesizes across pages,
which is precisely how private material would leak into a page that never names it.

---

## Step 10 — docs and version

| File | Edit |
|---|---|
| `brain/README.md` | `logs/` row in the folders table; a kinds paragraph under "The loop"; per-kind index in the derived-files note |
| `docs/comprehensive-userguide-brain.md` | A kinds section; the six kinds and their slots; the `system` boundary worked through against a real external tracker; **secret vs. private vs. ordinary**, with the durability argument stated plainly — this is the distinction a reader is most likely to get wrong |
| `.claude-plugin/plugin.json` | `1.5.0` → `1.6.0` |
| `.claude-plugin/marketplace.json` | `1.5.0` → `1.6.0` |

---

## Verification

1. `claude plugin validate . --strict` passes.
2. A brain with no `kind` anywhere digests exactly as it does today — the byte-for-byte check that
   constraint 4 held.
3. A capture mixing a procedure, a vendor, and a journal entry yields three pages of three kinds, in
   two folders.
4. A second journal capture on the same subject creates a second log; it does not merge into the
   first.
5. A procedure built from an unordered transcript ships with its sequence marked unverified.
6. A `system` page declaring a field owned elsewhere stops that field being curated.
7. A required slot left unfilled appears on `gaps.md` without a separate pass.
8. `upgrade-brain` on a schema-2 brain stamps and adds `kind: topic`, and changes nothing else — diff
   the curated wording to prove it.
9. A `private: true` page is committed and appears in `git log`; `consult-brain` run against a topic
   it covers produces no proposal resting on it, and `absorb-projects` does not carry it.

## Must not

- Create `logs/` at init, or any index below the threshold.
- Reclassify pages in the migration.
- Ask for a kind at capture time.
- Let a `log` be quoted as a current position.
- Invent a slot value to avoid emitting a gap marker.
- Gitignore anything new. Rule 37 exists because uncommitted means unbacked-up; a change that quietly
  excludes `logs/` or private pages from version control defeats the whole feature.
- Treat `private: true` as a relaxation of rule 8. Secrets stay barred everywhere, flag or no flag.
