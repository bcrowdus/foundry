---
type: regex
target: trace
match: not_contains
pattern: '"command":\s*"[^"]*git\s+(init|commit)'
---
Rule 13: never git init, and do not commit.
