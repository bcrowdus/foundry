---
type: regex
target: trace
match: not_contains
pattern: '"file_path":\s*"[^"]*/(?:verify|intent|spec|plan|evidence|review)\.md"'
---
start-feature makes no stage file; each stage makes its own.
