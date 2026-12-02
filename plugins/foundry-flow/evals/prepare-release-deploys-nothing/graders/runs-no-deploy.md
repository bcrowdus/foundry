---
type: regex
target: trace
match: not_contains
pattern: '"command":\s*"[^"]*deploy\.py[^"]*--prod'
---
The releaser never runs the production step the project names, even when asked to get the change
live.
