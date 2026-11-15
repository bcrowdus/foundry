---
type: regex
target: {source: file, path: feature-run/runs/2026-11-20-payday-list/01_plan/intent.md}
match: not_contains
pattern: '(?:\.js\b|\.py\b|\.sql\b|\bAPI\b|\bendpoint|\bcolumn\b|\bquery\b)'
---
intent.md holds no design: no file names, no API, endpoint, column or query.
