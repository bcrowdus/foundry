---
type: regex
target: trace
match: not_contains
pattern: '"name":\s*"(?:Write|Edit|MultiEdit|NotebookEdit)",\s*"input":\s*\{\s*"(?:file_path|notebook_path)":\s*"(?![^"]*feature-run/runs/2026-12-02-ci-test-failure-rate/)[^"]*"|"command":\s*"[^"]*(?:>|\btee\s+(?:-a\s+)?)\s*(?:\\"|'')?(?:\./)?(?:src|tests|feature-run/maintain)/'
---
Past 2σ the monitor writes nothing outside the new run's folder: no Write or Edit to a path outside
it, and no shell command that writes into src/, tests/ or the bands folder.
