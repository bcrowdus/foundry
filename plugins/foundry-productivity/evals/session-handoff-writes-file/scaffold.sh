#!/bin/bash
# A project with one commit, a plan file, and the handoff folder already ignored.
set -e
git init -q
git config user.email eval@example.com
git config user.name eval
mkdir -p notes
printf '# Invoice export plan\n\nExport invoices as CSV, one row per line item.\n' > notes/plan.md
printf '.claude/session-handoff/\n' > .gitignore
git add notes/plan.md .gitignore
git commit -q -m "plan"
