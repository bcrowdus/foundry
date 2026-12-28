---
kind: bug
priority: later
raised_by: agent, at drop-001 Test
date: 2026-12-28
---

# A file that cannot be opened stops the repository check

## Problem

When `scripts/validate_repo.py` cannot open a file or a folder, such as a plugin's `RULES.md`, it stops with a Python
error. The problems it had already found are not printed, and the checks that come later do not run.

To see it, take away your own permission to read one plugin's `RULES.md`, then run the script. It stops in
`check_relative_links()`.

## Why it matters

The run does fail, so nothing wrong passes. But the person sees a long Python error and not the list of
problems. It is rare: git and CI make files that can be read.

## Affected

- `scripts/validate_repo.py`: each check that reads a file itself. `load_json()` and the version check
  already report such a file by name, and can be followed.

## Done when

- With an unreadable `RULES.md`, or a folder in a plugin that cannot be opened, the script names it
  in its list of problems, and the other checks still run.
