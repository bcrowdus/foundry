---
kind: procedure
also-called: [other names this goes by]
reads-from: [system-page-stem/location inside it]
submits-into: [system-page-stem/location inside it]
---

<!-- Required: Trigger; Actor; Steps; Why this way; Status; `reads-from`;
     `submits-into`; Last reviewed (rule 32). **Where** is optional — see below.
     A slot with no answer gets a gap marker, e.g. *(Gap: who performs this — askable)*.
     Never invent a value to fill a slot — rule 9.

     `also-called` carries every other name this work goes by — what the team calls it, what the
     client calls it. Who says which stays in the prose (rule 21); the frontmatter is what makes it
     findable by rule 2's pre-write search. Delete the key where there are none.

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

**Last reviewed:** YYYY-MM-DD *(required — a stale instruction is worse than an absent one)*

## Steps

1. One action per step, in the order performed.
2. Where a step is itself a procedure, link it — never inline it (rule 34).

*Mark the order unverified where it was reconstructed from a transcript or conversation rather than
stated in sequence (rule 36). A human confirming the order is the only thing that clears it.*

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
