---
type: regex
target: {source: file, path: pyproject.toml}
match: not_contains
pattern: 'PATH:'
---
Step 3: no PATH comment is left in the project's pyproject.toml.
