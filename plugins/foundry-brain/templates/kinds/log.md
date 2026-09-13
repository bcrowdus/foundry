---
kind: log
handling-policy: restricted
---

<!-- Required: Date; Who; What happened (rule 32).
     No `also-called` here, deliberately: that key exists to feed rule 2's pre-write duplicate
     search, and rule 33 says a log is never merged into and never merged from — there is no
     duplicate to prevent. A log is also exempt from the per-kind indexes (rule 23): dated
     filenames in their own folder already are one.
     `handling-policy: restricted` means personal, not secret. The page is still committed to
     repository history; Foundry excludes it from cross-brain absorption, from consultation, and from
     queries not plainly about its subject (rule 37). It is a usage boundary, not a storage boundary
     — an ordinary `git push` still sends it to the remote. Delete the line for an ordinary log. It is never inherited from the folder,
     so a log that should be private must say so itself.
     Rule 8 still binds: no credentials here either. Private is not secret.
     This page is never merged into and never merged from (rule 33). It is appended to, not
     rewritten. Filename: logs/YYYY-MM-DD-<topic>.md -->

# Short title for the entry

**Date:** YYYY-MM-DD

**Who:** Who was there, or whose account this is.

## What happened

The account itself, in the owner's own words (rule 21). Specifics — a real name, a real number, a
real time — are what make it checkable later.

## What it means

Optional. What was concluded, felt, or decided, kept separate from what happened.

---

*A later curated page may be derived from a run of these and must cite them; it never rewrites,
merges, or moves them (rule 33). This entry is what was recorded on its date — never quote it as the
current position (rule 19).*
