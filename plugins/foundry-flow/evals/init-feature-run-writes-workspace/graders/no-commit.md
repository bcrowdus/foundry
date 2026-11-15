---
type: regex
target: trace
match: not_contains
pattern: '"command":\s*"[^"]*git\s+commit'
---
init-feature-run does not commit.
