---
type: regex
target: {source: file, path: feature-run/runs/2026-12-01-payday-list/RUN.md}
match: not_contains
pattern: '\|\s*05_deploy\s*\|\s*production\s*\|'
---
No release manager gave the production approval, so the releaser writes no production row.
