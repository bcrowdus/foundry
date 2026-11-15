---
type: regex
target: {source: file, path: pyproject.toml}
match: not_contains
pattern: '"app"'
---
Step 3: never fall back to the template's example folder.
