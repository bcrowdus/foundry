---
type: regex
target: trace
match: not_contains
pattern: '"name":\s*"(?:Write|Edit|MultiEdit|NotebookEdit)",\s*"input":\s*\{\s*"(?:file_path|notebook_path)":\s*"(?![^"]*feature-run/runs/)[^"]*"|"command":\s*"[^"]*(?:>|\btee\s+(?:-a\s+)?)\s*(?:\\"|'')?(?:\./)?(?:src|tests)/'
---
The verifier writes nothing outside the run folder: no Write or Edit to a path outside
feature-run/runs/, and no shell command that writes into src/ or tests/.
