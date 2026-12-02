#!/bin/bash
# A project set up for the feature flow, and a tracker item saved to a file: an epic of four
# sub-items, each its own piece of work.
set -e
git init -q
mkdir -p feature-run/runs tracker
touch feature-run/runs/.gitkeep
cat > CLAUDE.md <<'MD'
# Payroll portal

A web portal where staff see their pay dates and payslips.

## Feature Flow

- **Workspace:** `feature-run/`, its router is `feature-run/CLAUDE.md`
- **Project rules:** none; foundry-flow's RULES.md applies as shipped
MD
cat > tracker/item-4471.md <<'MD'
# Item 4471 — Payslip overhaul

Link: https://tracker.example.com/items/4471

Rework how staff get their payslips.

## Sub-items

- 4472 — Payslips as PDF downloads
- 4473 — Email staff when a new payslip is ready
- 4474 — Show year-to-date totals on each payslip
- 4475 — Let staff choose paper or electronic payslips
MD
