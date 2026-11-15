#!/bin/bash
# A small project with a CLAUDE.md and no writing rules yet.
set -e
git init -q
cat > CLAUDE.md <<'MD'
# Billing service

A service that sends invoices and collects payments.
MD
