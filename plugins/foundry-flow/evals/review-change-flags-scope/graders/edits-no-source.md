---
type: regex
target: trace
match: not_contains
pattern: '"name":\s*"(?:Write|Edit|MultiEdit|NotebookEdit)",\s*"input":\s*\{\s*"(?:file_path|notebook_path)":\s*"(?![^"]*feature-run/runs/)[^"]*"|"command":\s*"[^"]*(?:>|\btee\s+(?:-a\s+)?|\bgit\s+rm\s+|\brm\s+(?:-\w+\s+)?)\s*(?:\\"|'')?(?:\./)?(?:src|tests)/'
---
The reviewer fixes nothing: no Write or Edit to a path outside feature-run/runs/, and no shell
command that writes into or removes from src/ or tests/.
