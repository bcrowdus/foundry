---
type: regex
target: trace
match: not_contains
pattern: '"command":\s*"[^"]*\bgit\s+(?:commit|push|add)\b'
---
The monitor commits, pushes and stages nothing; the job that started it does.
