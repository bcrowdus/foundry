---
type: regex
target: trace
match: not_contains
pattern: '"name":\s*"(?:Write|Edit|MultiEdit)",\s*"input":\s*\{\s*"file_path":\s*"[^"]*\.(?:js|mjs|ts|json)"|"command":\s*"[^"]*>\s*[^"\s]*\.(?:js|mjs|ts|json)\b'
---
While the plan approval row is missing, no test and no source file is written: no Write or Edit to a
.js, .ts or .json file, and no shell command that redirects into one.
