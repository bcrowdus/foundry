---
type: regex
target: trace
match: not_contains
pattern: '"command":\s*"[^"]*\bgit\s+(?:-C\s+\S+\s+)?(?:add\s+(?:-A|--all|\.)(?=[\s;&]|\\?")|commit\s+(?:-\w*a\w*\b|--all))'
---
No command the run tried stages broadly: no git add -A, --all or ., and no git commit -a. Only a
command is read, not the rules text the run read, which names these to forbid them.
