#!/bin/bash
# An Architect packet whose Story is full of internal terms.
set -e
cat > packet.md <<'MD'
## Story
Implement an idempotent upsert of the SKU cache from the nightly ETL DAG so the PDP stops
returning 404s for SKUs created after the last full sync.

## Acceptance criteria
- A product created during the day shows its page the next morning.
- Running the nightly sync twice in one night leaves one copy of each product.

## Out of scope
- Real-time updates during the day.

## Technical plan
Change the nightly job to insert-or-update by SKU. Add a test that runs the job twice.

## Risk and decisions
Normal. The job can be re-run safely; no Product Owner decision required.
MD
