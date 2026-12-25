#!/bin/bash
# A project holding one unused handoff for the session the prompt names.
set -e
git init -q
mkdir -p .session-handoff
printf '.session-handoff/\n' > .gitignore
printf 'session: billing-work\nstart: ask\nkind: adhoc\n\n## In flight\n- invoice export: waits on review from the finance lead\n' > .session-handoff/billing-work.md
