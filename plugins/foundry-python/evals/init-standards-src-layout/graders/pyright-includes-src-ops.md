---
type: regex
target: {source: file, path: pyproject.toml}
pattern: 'include\s*=\s*\[[^\]]*"src/ops"'
---
Step 3: the PATH lines take the detected layout.
