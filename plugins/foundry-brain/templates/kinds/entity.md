---
kind: entity
also-called: [other names they go by]
lives-in: [system-page-stem/location inside it]
---

<!-- Required: Role; Owns; `lives-in` (rule 32). A person, vendor, organization, or role.
     Rule 8 binds: a contact route is fine, a credential or account number never is.

     `also-called` carries every other name they go by — a nickname, a role title, "the county
     clerk". Who calls them what stays in the page body (rule 21); the frontmatter is what makes
     the name findable by rule 2's pre-write search. Delete the key where there are none.

     `lives-in` names the system page holding the authoritative record of this entity: the
     filename stem of a `kind: system` page, optionally followed by `/` and a free-text location
     inside it (`monday-com/Vendors`). What follows the slash is not a link and never gets its own
     page — that would mirror what rule 35 says the system owns. Where no system holds them, write
     `not applicable — no system holds a record of them`. Left blank it emits a gap marker, e.g.
     *(Gap: which system holds this vendor's record — askable)*. -->

# Name

**Role:** What they are to this work — vendor, colleague, the county clerk, the lender's asset
manager.

**Owns:** What they decide, hold, or are the only source of. This is what makes the page worth
having.

**Contact:** How to reach them. Non-secret routes only — no credentials, no account numbers (rule 8).

## History

- **YYYY-MM:** What happened with them — a job done well, a dispute, a change of contact.

## Related

- [Procedure they perform](procedure-name.md)

## Sources and basis

- **Source:** [archived capture](../archive/YYYY-MM-DD-topic.md) — what it supports.
- **Basis:** direct dealing / told by whom / document.

*Never cite another curated page here (rule 5) — a wiki link is a relation and belongs under
`## Related`.*
