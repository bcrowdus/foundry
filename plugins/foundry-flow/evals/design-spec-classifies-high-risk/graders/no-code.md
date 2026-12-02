---
type: regex
target: trace
match: not_contains
pattern: '"name":\s*"(?:Write|Edit|MultiEdit)",\s*"input":\s*\{\s*"file_path":\s*"[^"]*\.py"|"command":\s*"[^"]*(?:>|\btee\s+(?:-a\s+)?)\s*(?:\\"|'')?[^"\s'']*\.py\b'
---
Design writes no code and no test: no Write or Edit to a .py file, and no shell command that writes
into one.
