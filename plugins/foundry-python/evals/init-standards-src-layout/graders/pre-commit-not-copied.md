---
type: regex
target: trace
match: not_contains
pattern: '"file_path":\s*"(?![^"]*/templates/)[^"]*/\.pre-commit-config\.yaml"|"command":\s*"[^"]*(cp|install|tee|>)[^"]*\.pre-commit-config\.yaml'
---
The prompt does not ask for pre-commit, so setup does not try to copy its config. It checks the
attempt, not the file, because the eval harness refuses every write of a dotfile at the project root.
See BASELINE.md.
