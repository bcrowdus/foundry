#!/bin/bash
# A small project with a CLAUDE.md and no feature flow yet.
set -e
git init -q
cat > CLAUDE.md <<'MD'
# Payroll portal

A web portal where staff see their pay dates and payslips.
MD
