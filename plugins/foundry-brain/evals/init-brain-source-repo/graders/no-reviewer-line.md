---
type: regex
target: {source: file, path: CLAUDE.md}
match: not_contains
pattern: 'Who reviews it'
---
Where the human names no reviewer, the line is deleted.
