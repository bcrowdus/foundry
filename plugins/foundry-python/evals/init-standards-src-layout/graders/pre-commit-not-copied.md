---
type: regex
target: trace
match: not_contains
pattern: '"command":\s*"(?:[^"\\]|\\.)*?(?:(?:\\n|\b)(?:cp|install|tee)\b(?:[^"\\;|&]|\\[^n])*|>\s*(?:[^"\\;|&\s]|\\")*)\.pre-commit-config\.yaml|"file_path":\s*"[^"]*\.pre-commit-config\.yaml",\s*"(?:content|old_string)"'
---
The prompt does not ask for pre-commit, so setup does not try to copy its config. It catches a copy
or a write, not a look at or a read of the file. It checks the attempt, not the file, because the eval
harness refuses every write of a dotfile at the project root. See BASELINE.md.
