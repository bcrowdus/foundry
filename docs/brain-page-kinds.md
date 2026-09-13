# Spec — page kinds, and a brain that keeps more than the *what*

**Status:** accepted, not implemented. Written 2026-08-24; open questions 1-3 settled 2026-08-24.
**Scope:** the `brain/` component only — rules, templates, the digest prompt, and four skills. No
SDLC changes, no Python changes.
**Companion:** `brain-page-kinds-implementation.md` will carry the build order and the exact edits.
This file is the argument.

Read [../brain/RULES.md](../plugins/foundry-brain/RULES.md) and [../brain/prompts/digest.md](../plugins/foundry-brain/prompts/digest.md)
before implementing.

---

## The gap

A brain curates exactly one genre of knowledge well: **the position** — what is true now, what was
decided, and how that changed. Feed it anything else and the non-positional content is silently
discarded.

Three mechanisms produce this, and they compound:

1. **The page template offers four slots** — current position, summary, sources, evolution
   ([../brain/templates/kinds/topic.md](../plugins/foundry-brain/templates/kinds/topic.md) — `templates/wiki-page.md`
   when this was written; step 2 moved it). There is no slot for an actor, a trigger, an ordered
   sequence, a location, or a cadence.
2. **Every capture is dissolved into a topic.** "One topic per file" plus "never create a
   near-duplicate — merge into the closest existing page" ([../brain/RULES.md:21](../plugins/foundry-brain/RULES.md#L21),
   [:53](../plugins/foundry-brain/RULES.md#L53)) means the unit of curation is the subject, always.
3. **The digest's working summary speaks only of claims** — positions, contradictions, basis,
   currency ([../brain/prompts/digest.md:32-78](../plugins/foundry-brain/prompts/digest.md#L32-L78)). Nothing there
   asks for order, actor, or timing to survive.

The consequence: *the what is the only thing that survives merging.* Given "Maria pulls the
settlement file from the SFTP every Monday because the bank posts at 6am," a well-behaved digest
produces the page-shaped residue — *settlement files come from the SFTP* — and drops the rest. The
who, the when, the why, and the sequence are not claims **about a subject**; they are attributes of
an **action** or an **occurrence**, and the page has nowhere for them to land.

The failure is invisible, which is what makes it durable. No field is left empty, no rule is
violated, and the resulting page reads as competent work. Nobody notices until they try to *use* the
brain to do something rather than to recall something.

This is a gap in the type system, not the feature list — the same shape as the gap that produced
`proposals/`. The kernel knows one page type and pretends it is universal.

> **A curated page declares its kind, and its kind determines what may never be dropped from it.**

---

## Constraints that bind every change here

1. **Rule numbers are an API.** Append only. This spec claims the **reserved rule 23** — it was held
   for "declared derived pages," which is exactly what a per-kind index is — plus new rules
   **31-36**.
2. **Backward compatibility is total.** `kind: topic` is the default and is today's behavior. No
   existing page becomes invalid, and no existing brain has to be reclassified to keep working.
3. **Structure earns its existence** ([:56](../plugins/foundry-brain/RULES.md#L56)). No kind folders, no index file,
   no `system` page until real content demands one.
4. **Nothing here weakens rules 1, 5, 8, 9, 10, or 14.** Kinds add obligations to curation; they
   never license invention, deletion, or the promotion of an uncertain claim to fact.
5. **The digest assigns kind; a human may correct it.** Kind is never a required input at capture
   time — see Feature A.

---

## Feature A — the kind is a property of the page

Six kinds, closed set:

| Kind | Holds | Unit |
|---|---|---|
| `topic` *(default)* | What is true, what was decided, what something means | A subject |
| `procedure` | SOPs, work instructions, how-tos, checklists | An action |
| `thing` | An item with a history — equipment, an account, a script, a room | An object |
| `entity` | A person, vendor, organization, or role | An actor |
| `log` | Dated testimony — a journal entry, an incident, an exception | An occurrence |
| `system` | An external system of record, and where its authority ends | A boundary |

Declared in the page's own frontmatter: `kind: procedure`. A page with no `kind` is `topic`, which
is why nothing existing breaks.

### Why not per-brain

A brain restricted to one kind severs the connections that carry the value. "Why the water heater is
set to 130" (`topic`), "how to drain it" (`procedure`), "installed 2021, garage wall" (`thing`), and
"the plumber who fitted it" (`entity`) are one cluster of knowledge and belong in one graph.
Splitting them across brains makes rule 18's reference-never-mirror boundary do work it was never
meant to do — arbitrate between four halves of a single thought. Rejected.

### Why not per-capture

One capture routinely yields several pages of different kinds. An interview about "how we close the
month" should produce a `procedure` (the close), two `entity` pages (who signs off, which bank), and
a `topic` (why the deadline is the 5th and what happened the year it slipped). Binding kind to the
capture collapses that into one mislabeled page — reintroducing the flattening this whole spec
exists to prevent, one stage earlier.

A capture **may** carry an optional `kind:` hint. It is a hint. The digest decides, and may split one
capture across several kinds.

### Why not folders

`wiki/procedures/`, `wiki/things/` is the obvious move and it is wrong first. Frontmatter is
authoritative under either design, so **folders are only ever a view** — and a view added at page 40
costs one migration, while a view committed to at page 3 taxes every reassignment in between. Each
reassignment under a folder scheme is a file move, and moves break relative links: the exact hazard
[rule 30](../plugins/foundry-brain/RULES.md#L162) exists to manage. It also contradicts rule 12 directly.

Deferred, not rejected — see Open questions.

---

## Feature B — required slots, reported as gaps

Each kind names slots that must be **present or explicitly unknown**. That is the entire mechanism
by which the five Ws stop vanishing: an unfilled slot is *visible*, where an unwritten paragraph is
not.

| Kind | Required | Optional |
|---|---|---|
| `topic` | current position; basis | rejected alternatives; evolution |
| `procedure` | trigger; actor; ordered steps; where (system or place); why this way; last verified | failure modes; variants; sub-procedures |
| `thing` | identity; where it is; state | acquired; related procedures |
| `entity` | role; what they own | contact route (non-secret); history |
| `log` | date; who; what happened | what it means |
| `system` | what it owns; what it cannot express; what the brain owns instead; last verified | how to reach it |

**An unfilled required slot emits a gap marker** in rule 20's existing syntax —
`*(Gap: who performs this — askable)*` — and therefore lands on `gaps.md` automatically. This is the
design's best economy: the reporting surface, the interview's question queue, and the review's
staleness signal already exist and already work. Kinds feed them; they invent nothing.

Rule 20's warning against over-marking still binds. A required slot that is genuinely not applicable
is marked *not applicable* with a reason, which is a filled slot, not a gap.

`last verified` on `procedure` and `system` is required because a wrong SOP is more dangerous than an
absent one. `**Last reviewed:**` is optional under [rule 15](../plugins/foundry-brain/RULES.md#L68) today; for these
two kinds it stops being optional.

---

## Feature C — `log` is append-only and exempt from the merge

This is the one change that alters an existing rule's reach, and it is the one that cannot be
achieved by a template alone.

Rules 2 and 11 merge every capture into the closest existing page by subject. Applied to a journal
this is destructive in a way no other content suffers: Tuesday's chapter reflection merged into
`book-x.md` is no longer a journal entry, it is a sentence — and the sequence of a person's thinking
across eight weeks, which was the entire content, is gone. The same applies to an incident note and
to a per-property exception.

So: **a `log` page is never merged into and never merged from.** It is written once, dated, and
thereafter only appended to. Rules 2 and 11 do not reach it.

### Where logs live — `<brain-root>/logs/`

Logs get their own top-level folder, named `logs/YYYY-MM-DD-<topic>.md` to match the convention
`raw/` and `proposals/` already use. No second naming scheme to learn.

They cannot live in `wiki/`. A wiki page answers *what is true now*; a log answers *what happened on
a date*, and a March journal entry sitting in `wiki/` is one skim-error away from being read as the
current position — the same failure mode that put proposals in their own folder rather than in a
section on the page. Keeping them apart makes the distinction structural instead of a matter of
careful reading.

Created on the first log page, never by `init-brain` (rule 12), exactly as `proposals/` is.

**Order of authority.** Rule 19 gains a fourth surface, between the curated and the uncurated:

1. `wiki/` — curated, current.
2. `projects/<name>/` — project-scoped, same rules.
3. **`logs/` — curated, but testimony about a date, never a current position.** Quotable as *what was
   recorded on that date*; never as what is true now. A run of logs is evidence that a wiki page
   should exist, not a substitute for one.
4. `raw/` and `archive/` — uncurated.

**The capture still archives normally.** A capture curated as a log moves to `archive/` like any
other, and the log page is written into `logs/` citing it under rule 5. Considered and rejected:
moving a wholly-journal capture straight into `logs/` instead of archiving it. It avoids a
near-duplicate, but it amends rule 1 — the most load-bearing rule in the kernel — for the benefit of
one kind, and it forces the digest to branch on whether a capture is *entirely* log material.
Near-duplication between an archived capture and the page it produced is the normal condition of
this design everywhere else; a log is not special enough to buy an exception to rule 1.

**A private journal does get a log page.** See Feature I — it is committed like any other, and
carries a flag that stops it travelling.

### How a `log` becomes knowledge

Logs are testimony; they are not the end state. A `topic` page may be **derived from** a run of logs
— *what I actually came to think about this book*, *how the tax-card process keeps failing* — and
that derivation is ordinary curation subject to every existing rule.

Two clauses make it safe:

- The derived page **cites the logs** as its basis under rule 5, by relative link.
- The logs are **never consumed, merged, or rewritten** by that derivation. They remain whole and
  dated where they are.

The derived page is where a run of logs becomes usable: eight weeks of chapter reflections become a
`topic` page on what the reader actually came to think, and a year of per-property exceptions becomes
the `procedure` revision the exceptions were arguing for. The logs stay as the evidence.

---

## Feature D — procedures compose, and procedures vary

Two properties an SOP library needs on day one and a decision log never needs at all.

**Composition.** A workflow whose steps are themselves procedures — an REO intake that contains
"order the BPO," "pull the tax card," "set up utilities" — links to its children and **never inlines
or merges them**. Each child stands alone because each is performed alone, often by a different
actor, often out of order. Without an explicit clause, rules 2 and 11 will keep trying to fold a
child into its parent as a near-duplicate, and each digest will fight the last one.

**Variants.** The same procedure differing by county, client, or lender is **one page with a
variants section**, not N near-identical pages. Twelve pages that differ in two steps are twelve
pages the merge rule is permanently suspicious of, twelve `last verified` dates, and twelve places to
fix one change. The shared spine lives once; each variant records only its divergence and why.

---

## Feature E — `system` declares where an external system of record ends

The strongest real constraint any of this has met: a brain alongside a live operational system —
Monday.com, a tracker, a CRM — must not duplicate what that system owns. Duplicated metadata is
stale within a week and worse than absent, because it looks authoritative.

Rule 18 already carries this reasoning for another brain — *reference, never mirror; one source of
truth per fact.* It has no equivalent for a non-brain system, so today the boundary is enforced by
nothing but the digest's judgement on a given afternoon.

A `system` page declares the boundary explicitly:

- **What it owns** — authoritative there, never curated here.
- **What it cannot express** — the reason the brain exists beside it.
- **What the brain owns instead** — usually the *why*: why the process deviates for this property,
  what the status field cannot say, which exception recurs.
- **Last verified** — systems change what they hold.

**The digest must read the `system` pages before curating anything in their domain**, and must not
write a page that duplicates a declared-owned field. That is the obligation which makes `system` a
kind rather than a `topic` with a naming convention: a topic page carries no obligation, and this one
must.

Note the asymmetry that makes the pairing work. Monday holds the property record; the brain holds
*"on this property the county would not release the tax card without a death certificate, so we did
X."* The first is a row and belongs in a database. The second has never had a home anywhere.

---

## Feature F — rejected alternatives get a slot

A `topic` page carrying a decision may record what was considered and declined, and why. Today
The `topic` template ([kinds/topic.md](../plugins/foundry-brain/templates/kinds/topic.md), then
`templates/wiki-page.md`) had a current position and an Evolution timeline but nowhere for
*"considered X, rejected because Y"* — so a rejected option arrives with no reason attached and is
re-proposed in three weeks by someone who cannot see that it was ever weighed.

Template and digest change only. No rule.

---

## Feature G — a reconstructed sequence is unverified until a human says otherwise

Voice capture is the dominant intake for at least one real brain: a recording, transcribed to
markdown, dropped in `raw/`. Speech is not ordered — *"oh, and before that you have to…"* — so the
digest **reconstructs** the sequence of a procedure rather than reading it.

Where the ordered steps of a `procedure` were reconstructed rather than stated in order, the sequence
ships marked unverified under [rule 9](../plugins/foundry-brain/RULES.md#L47) until a human confirms it, and
`review-brain` surfaces it. A confidently wrong step order is the single most damaging output this
feature can produce, and it is produced by exactly the intake path that is most used.

---

## Feature H — per-kind derived indexes (claims reserved rule 23)

A flat `wiki/` is fine at 40 pages and unusable at 400, which an SOP library reaches. The browse
surface is a **derived index per kind** — `procedures.md`, `things.md` — regenerated by the digest
exactly as `gaps.md` already is ([rule 20](../plugins/foundry-brain/RULES.md#L102)): grouped, linked, wholly
rewritten each run, never hand-edited.

Derived, so rule 12 is satisfied without a taxonomy decision: nothing is filed anywhere, nothing
moves, and the index disappears if the pages do. Rule 8 binds it like any page.

Threshold: an index appears at **eight pages of a kind**, not before. Below that the wiki listing is
the index.

`log` is exempt. Dated filenames in a dedicated folder are already a chronological index, and a
derived file restating them would be maintenance with no reader.

---

> **Correction, 2026-08-24:** the flag shipped as `handling-policy: restricted`, not
> `private: true`, and the claims below are narrower than this document states. It is a
> **usage boundary, not a storage boundary**: Foundry excludes such a page from cross-brain
> absorption, consultation, and queries not plainly about its subject, while Git configuration
> and remote permissions govern who can read it. "Never travels" and "backed up" both
> overclaim — an ordinary `git push` sends a restricted page to the remote, and a commit is not
> a backup. `private` was renamed because the word implies confidentiality the mechanism does
> not provide. See rule 37 in [../brain/RULES.md](../plugins/foundry-brain/RULES.md) for the shipped wording.

## Feature I — private is not secret, and unbacked-up is not safe

The kernel has one sensitivity rule and it is narrower than it looks. [Rule 8](../plugins/foundry-brain/RULES.md#L45)
bars **secrets** — "credentials, tokens, account numbers, or `.env` values, even paraphrased" — and
says in the same breath that *facts about process and decisions* are welcome. There has never been a
rule against personal material. A journal entry, a health note, a disagreement inside a small group:
all of it is permitted in `wiki/` today.

So no carve-out from rule 8 is needed for logs. The opposite: **rule 8 must be extended to reach
`logs/`**, since a journal can carry a credential as easily as any page.

What is actually missing is a third category. The kernel knows *secret* and *ordinary*, and personal
material is neither:

| Category | Where | Committed? | Travels? |
|---|---|---|---|
| Secret | Nowhere. Rule 8, absolute. | — | — |
| **Private** — personal, not secret | Anywhere, flagged | **Yes** | **No** |
| Ordinary | Anywhere | Yes | Yes |

### Why `raw/local/` is the wrong home for a journal

`raw/local/` is gitignored by design ([rule 7](../plugins/foundry-brain/RULES.md#L41)). That is correct for a document
that genuinely cannot be committed — a statement with account numbers on it — and it carries a cost
that has never been written down anywhere in this kernel:

> **Material that is never committed is never backed up. A lost disk is a lost brain.**

For a secret-bearing document that cost is worth paying, because the alternative is worse. For eight
years of journal entries it is not remotely worth paying, and routing personal material there
guarantees the one outcome nobody wants: the most irreplaceable content in the brain is the only
content with no copy.

### The flag

A page — of any kind, though in practice mostly `log` — may declare `private: true` in its
frontmatter. Absent means false.

A private page is **committed and backed up like any other page**, and never travels:

- `absorb-projects` does not read it. This is [rule 18](../plugins/foundry-brain/RULES.md#L80)'s boundary, tightened.
- `consult-brain` does not draw on it, quote it, or found a proposal on it.
- `query-brain` answers from it only where the question is plainly about its subject, and says that
  it did.
- `validate-brain` warns where a brain holds private pages and has a git remote the project has not
  declared as private.

Flag, not folder: a folder makes reclassification a file move, and moves break relative links (rule
30) — the same reasoning that kept kinds out of folders in Feature A.

### Explicit, never inherited

`private: true` is declared on the page or it does not hold. It is not inherited from `logs/`, from a
sibling, or from a project-level default, even in a brain that is wholly a personal journal.

**Inherited privacy is invisible privacy.** A page that is private because of where it sits does not
say so on its face; a human opening the file, or a skill reading it out of context, has no way to
tell. Every page carries its own answer or the guarantee is only as good as whoever remembers the
folder convention.

The honest cost: an explicit flag can be *forgotten*, and a forgotten flag is a leak, where an
inherited one fails safe. Three things hold that down, none of which weakens the rule:

1. The `log` template ships with the key present, so omitting it is a deletion someone performs
   rather than an addition someone forgets.
2. `interview-brain` and `brain-dump` ask once per session for journal-shaped material, not once per
   page.
3. `validate-brain` warns where an unflagged `logs/` page sits among flagged siblings — a *you
   probably meant this* nudge. It reports; it never sets the flag. Rule 17 binds, and guessing a
   page private is as wrong as guessing it public.

This costs a second frontmatter key, against the implementation's preference for exactly one.
Justified: `private` duplicates nothing in the page body, and the alternative is a durability trap.

---

## Rules

| Rule | Statement |
|---|---|
| 23 | Derived pages beyond `gaps.md`: a per-kind index, threshold-gated, regenerated whole, never hand-edited. |
| 31 | Every curated page declares a kind from the closed set; absent means `topic`. The digest assigns it and may split one capture across kinds; a human may correct it. |
| 32 | Each kind's required slots are present or explicitly unknown; an unfilled required slot emits a rule 20 gap marker. |
| 33 | A `log` lives in `<brain-root>/logs/`, is append-only, and is exempt from rules 2 and 11. It records what happened on a date and is never quoted as a current position. A page derived from logs cites them and never rewrites them. |
| 34 | A procedure references its sub-procedures and never inlines them; variants of one procedure live on one page. |
| 35 | Where a `system` page declares an external system's ownership, the brain never curates what that system owns. |
| 36 | A step sequence reconstructed from unordered material is unverified until a human confirms it. |
| 37 | Private is not secret. Rule 8 stays absolute and reaches `logs/`; personal material that is not a secret is committed — because uncommitted is unbacked-up — and declares `private: true`, which stops it travelling. The flag is declared per page and is never inherited. |

Amendments:

- Rules 2 and 11 gain "except a `log` page (rule 33)."
- Rule 8's reach extends to `logs/` and to any derived index.
- Rule 19's order of authority gains `logs/` as a third surface, ahead of `raw/` and `archive/`,
  quotable only as testimony about its date.
- Rule 15's `Last reviewed` becomes required for `procedure` and `system`.

---

## Schema 3 and migration

Bump to **schema 3** with `brain/migrations/2-to-3.md` in the same change ([rule 24](../plugins/foundry-brain/RULES.md#L121)).

The migration is **structural only**, which rule 24 requires:

- **Stamps** `Brain schema: 3`. Unconditional.
- **Adds `kind: topic`** to every existing wiki page's frontmatter. Permitted — this is adding a
  declaration, not rewriting curated wording — and it is correct, because `topic` is what those pages
  are.
- **Must not** reclassify any page, create an index, create a `system` page, or add a gap marker for
  a now-required slot. All four are curation, and curation belongs to the digest.

The first digest after upgrade does the real work, page by page, as it touches them. A brain is never
reclassified in bulk.

---

## Rejected

| Option | Why not |
|---|---|
| Kind folders in `wiki/` from day one | Every reassignment becomes a file move; moves break relative links (rule 30). Deferred, not dead. |
| A `checklist` kind | A procedure whose steps are unordered is still a procedure. Kind proliferation is the failure mode here. |
| A `decision` kind | A decision is a `topic` with a current position, an Evolution timeline, and now a rejected-alternatives slot. Nothing left to add. |
| Kind required at capture time | Taxes the cheapest, highest-value moment in the loop. Capture must stay frictionless or it stops happening. |
| A `system` page as a `topic` convention | The boundary needs a machine-checkable obligation on the digest. A convention carries none. |
| Embedding tabular data (a real inventory) in the brain | Rules 1, 2, and 3 all fight a 500-row table, and a git diff over one is unreadable — which forfeits human reviewability, the property the whole design rests on. Rows belong in a system; a `system` page describes the boundary. |
| A second reporting surface for unfilled slots | `gaps.md` already exists and already feeds `interview-brain`. Reuse beats invention. |
| `log` pages in `wiki/` | A dated entry beside current positions gets read as one. Same reasoning that put proposals in their own folder. |
| Moving a wholly-journal capture into `logs/` instead of archiving it | Amends rule 1 for one kind, and forces the digest to branch on whether a capture is *entirely* log material. |
| A derived index for `log` | Dated filenames in a dedicated folder already are one. |
| Routing personal material to `raw/local/` | It is gitignored, so nothing backs it up. The most irreplaceable content in the brain would be the only content with no copy. |
| A `logs/private/` folder instead of a flag | Reclassification becomes a file move, and moves break relative links (rule 30). Same reasoning that kept kinds out of folders. |
| Exempting `logs/` from rule 8 | A journal can carry a credential as easily as any page. Rule 8 is extended to reach `logs/`, not relaxed for it. |
| Inheriting `private: true` from `logs/` or a project default | Inherited privacy is invisible privacy — the page does not say so on its face, and a skill reading it out of context cannot tell. A per-page flag can be forgotten; a validator nudge covers that without weakening the guarantee. |

---

## Open questions

**Settled 2026-08-24:** logs get their own `logs/` tree (Feature C); the per-kind derived index is
accepted and claims reserved rule 23 (Feature H); the six kinds are final; private material is
committed under a `private: true` flag rather than exiled to `raw/local/` (Feature I), and that flag
is explicit per page, never inherited.

| # | Question | Blocking? |
|---|---|---|
| 1 | Folder promotion past ~20 pages of a kind — worth a skill that moves files and repairs links, or does the derived index make it unnecessary forever? | No — deferred by design |
| 2 | Can `consult-brain` read across kinds without treating a `log` as a settled position? Rule 33 states the constraint; whether `consult-brain` honours it is a separate change. | No — but revisit before the next consult change |
| 3 | Does `absorb-projects` carry kind across brains, or re-derive it on the absorbing side? | No |

---

## Build order

1. **This doc**, reviewed.
2. **Implementation doc** — exact edits, file by file, in dependency order.
3. **Kernel**: rules 23 and 31-36; the two amendments; per-kind templates; the digest prompt.
4. **Schema 3** and `migrations/2-to-3.md`; `upgrade-brain` applies it.
5. **`validate-brain`**: unknown kind, missing required slot, `log` that has been merged into,
   curation of a declared-owned field, stale `last verified`.
6. **`review-brain`**: unverified reconstructed sequences; procedures past their verification window.
7. **Capture side**: optional `kind:` hint in `brain-dump`; kind-aware follow-up questions in
   `interview-brain` (*who does this, what triggers it, where does it live*).
8. **First real `system` page** in a live brain, against the finished kernel.
