---
kind: procedure
also-called: [other names this goes by]
reads-from: [system-page-stem/location inside it]
submits-into: [system-page-stem/location inside it]
---

<!-- Required: Trigger; Actor; Steps; Step order; Why this way; Status; `reads-from`;
     `submits-into`; Last reviewed (rule 32). **Where** is optional — see below.
     A slot with no answer gets a gap marker, e.g. *(Gap: who performs this — askable)*.
     Never invent a value to fill a slot — rule 9.

     `also-called` carries every other name this work goes by — what the team calls it, what the
     client calls it. Who says which stays in the page body (rule 21); the frontmatter is what
     makes it findable by rule 2's pre-write search. Delete the key where there are none.

     `reads-from` and `submits-into` name the systems this work consults and feeds (rule 35). Each
     value is the filename stem of a `kind: system` page, optionally followed by `/` and a
     free-text location inside it (`monday-com/REO Reimbursements`). What follows the slash is not
     a link and never gets its own page — that would mirror what rule 35 says the system owns. Both
     are lists: a procedure routinely touches several. These two verbs are the complete set; do not
     invent `creates`, `updates`, or `archives-to`. Where the work touches no system, write
     `not applicable — touches no system`. Left blank, either emits a gap marker.

     Together with `lives-in` on entities and things, these are what let anyone ask "if this system
     is replaced, what breaks?" with a single search across frontmatter. -->

# What this procedure does

**Trigger:** What starts it — an event, a date, a request. Not "when needed".

**Actor:** Who performs it, by name or role. "Someone" is an unfilled slot.

**Status:** `in force` / `superseded by [page](other-procedure.md)` / `no longer performed — why`.
A discontinued procedure with no status reads as current, and someone follows it.

**Where:** *Optional.* The physical place or site it happens in — a courthouse, a warehouse, a
client's office. The systems it touches are in `reads-from` and `submits-into`, not here. Delete
this line for work that happens wherever the actor is sitting; "at your desk" is noise, and a slot
answered with noise teaches the reader to skip every other slot.

**Why this way:** What this order or method protects against. The step nobody understands is the
step someone will skip.

**Step order:** one of the three forms below *(required — absent or empty means not yet assessed,
which is never trusted)*

**Last reviewed:** YYYY-MM-DD *(required — a stale instruction is worse than an absent one)*

## Steps

1. One action per step, in the order performed.
2. Where a step is itself a procedure, link it — never inline it (rule 34).

*The `**Step order:**` slot above records where this sequence came from, and it has exactly three
forms (rule 36):*

- `stated in sequence — <who>, <when>` — *someone narrated or wrote the steps in the order they are
  performed. The only form a digest may write on its own, and only where the source genuinely stated
  an order.*
- `reconstructed — unverified` — *assembled from a transcript, a conversation, or scattered notes.*
- `reconstructed — confirmed by <who> on <YYYY-MM-DD>` — **only a human writes this form.**

*This slot fails closed: **absent, empty, or anything outside those three forms is never trusted.** A
confidently wrong step order is the most damaging thing this kernel can produce, so the order has to
earn being trusted rather than be trusted by default.*

*Absent or empty means **nobody has assessed this order yet** — the digest clears that itself the next
time it edits the page. It is not the same as `reconstructed — unverified`, which says someone looked
and the material was unordered, and which **only a human who performs the work can clear**.*

## Failure modes

- **What goes wrong:** how it shows up, and what to do about it.

## Variants

- **[Context — a county, a client, a lender]:** only what differs from the steps above, and why.
  Divergences live here, never as a near-duplicate page (rule 34).

## Sub-procedures

- [Linked procedure](procedure-name.md) — what it covers.

## Sources and basis

- **Source:** [archived capture](../archive/YYYY-MM-DD-topic.md) — what it supports.
- **Basis:** performed by the person who described it / read from a document / observed / inference.
  For a procedure this distinction carries most of the trust.

*Never cite another curated page here (rule 5) — a wiki link is a relation and belongs under
`## Sub-procedures` or `## Related`.*
