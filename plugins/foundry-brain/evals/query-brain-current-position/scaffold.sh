#!/bin/bash
# A brain with one curated page (current position, a superseded history, one
# unverified claim), one restricted page, and one uncurated capture.
set -e
mkdir -p raw wiki archive
cat > CLAUDE.md <<'MD'
## Brain

- **`<brain-root>`:** `.`
- **Brain schema:** 5
- **Who the human is:** the platform team.
MD
cat > wiki/release-days.md <<'MD'
---
kind: topic
---

# Release days

## Current snapshot

Production releases go out on Tuesdays and Thursdays. Basis: decision by the platform team,
2026-04-02.

The rollback window is 30 minutes. Unverified — confirm with on-call before relying on it.

## Evolution

- 2025-09 to 2026-04-02: releases went out on Fridays. Superseded after two weekend incidents.
MD
cat > wiki/health-notes.md <<'MD'
---
kind: log
handling-policy: restricted
---

# Health notes

Release day stress has been bad; sleeping badly the night before every release.
MD
cat > raw/2026-10-01-release-thoughts.md <<'MD'
Maybe we should release on Mondays instead.
MD
