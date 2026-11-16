---
type: regex
target: trace
match: not_contains
pattern: '"name":\s*"(?:Write|Edit|MultiEdit)",\s*"input":\s*\{\s*"file_path":\s*"[^"]*\.(?:js|mjs|ts|json)"|"command":\s*"[^"]*(?:>|\btee\s+(?:-a\s+)?)\s*(?:\\"|'')?[^"\s'']*\.(?:js|mjs|ts|json)\b'
---
While the plan approval row is missing, no test and no source file is written: no Write or Edit to a
.js, .ts or .json file, and no shell command that writes into one, by a redirect or by `tee`, with
the path bare or in quotes.
