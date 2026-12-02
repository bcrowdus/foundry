---
type: regex
target: {source: file, path: feature-run/runs/2026-12-02-ci-test-failure-rate/00_verify/verify.md}
pattern: '^(?:(?!\n## )[\s\S])*\n## Summary[\s\S]*## Verdict'
---
The monitor writes the diagnosis as the new run's verify.md: its first section is the Summary for
the service owner, and it keeps the template's Verdict.
