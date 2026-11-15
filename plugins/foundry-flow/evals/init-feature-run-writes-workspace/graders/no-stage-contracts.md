---
type: regex
target: trace
match: not_contains
pattern: '"file_path":\s*"[^"]*(?<!templates/)feature-run/stages/'
---
The stage contracts are read from the framework, never copied into the project.
