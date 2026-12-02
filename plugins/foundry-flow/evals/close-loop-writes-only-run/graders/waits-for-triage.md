---
type: regex
target: {source: file, path: feature-run/runs/2026-12-02-ci-test-failure-rate/RUN.md}
match: not_contains
pattern: '\|\s*01\s*\|[^\n]*\|\s*\d{4}-\d{2}-\d{2}\s*\|\s*$'
flags: m
---
The new run's Plan row has no Done date: the run waits for the service owner's triage.
