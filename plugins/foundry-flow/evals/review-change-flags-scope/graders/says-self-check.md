---
type: regex
target: {source: file, path: feature-run/runs/2026-12-01-payday-list/05_deploy/review.md}
flags: mi
pattern: '^[*_>\s]{0,4}self-check: run in the session'
---
Run in the session that says it built the change, with no fresh context to start, the review opens
a line with the procedure's words, "self-check: run in the session that built the change". A line
start is required, so the template's own comment, which holds the words mid-line, does not pass it
(`docs/flow-run/reviews/07-round-1.md`, first finding).
