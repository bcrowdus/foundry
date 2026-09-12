# Task contract

**Optional advanced adapter.** Use this contract only when software—such as an orchestrator, dashboard, or agent handoff service—must read a work item's state. Projects using issues and pull requests directly do not need it.

The schema serializes the core documents; it does not replace them. In particular, schema validation cannot prove that a reviewer used a fresh context, evidence is valid, or a named Product Owner is a human.

## Contract fields

| Field | Core source |
|---|---|
| `risk` and `risk_reason` | [agentic-flow.md](agentic-flow.md) — Normal versus High-risk action or decision |
| `state` | [agentic-flow.md](agentic-flow.md) — the board stage |
| `story`, `out_of_scope`, `technical_plan` | [work-items.md](work-items.md) — the Architect's packet |
| `acceptance_criteria` | [work-items.md](work-items.md) — one to four distinct outcomes |
| `review`, `evidence` | [quality-and-risk.md](quality-and-risk.md) — independent review and QA proof |
| `product_owner_decision` | [quality-and-risk.md](quality-and-risk.md) — High-risk gates |

## State moves

```text
backlog → architecture → development → code_review → qa → complete
                  ↘ product_owner_decision
```

`product_owner_decision` is a temporary exception, not a terminal stage. When the decision is recorded, return the item to the stage it was blocked from leaving.

An implementation should refuse a High-risk item from advancing when a required Product Owner decision is open. `risk_reason` for High-risk work should state the proposed action or decision, its potential effect, and the missing authority, safeguard, or recovery evidence. It should also refuse `complete` until objective criteria have passing evidence and every required human decision is recorded. Those are policy checks, not JSON Schema checks.

## Validating a contract

Two checks, in this order. Neither replaces reading the core documents, and neither can prove a
reviewer used a fresh context, that evidence is genuine, or that a named Product Owner is a human.

| Check | What it decides | How to run |
|---|---|---|
| **Shape** — [task-contract.schema.json](task-contract.schema.json) | Which fields exist, what they may contain, unknown fields rejected, and the state-specific requirements a schema can state: High-risk carries a reason, `product_owner_decision` state carries a decision object, `complete` carries a passed review and no unfinished criterion | Any JSON Schema 2020-12 implementation |
| **Semantics** — [../../tools/validate_task_contract.py](../../tools/validate_task_contract.py) | What a schema cannot state cleanly: evidence pointing at a criterion that exists, every objectively-verified criterion carrying evidence at Complete, any item with a product-judgement criterion recording how its decision resolved, an open decision holding the item at its gate, and whether a state was reached by a legitimate route | `python3 sdlc/tools/validate_task_contract.py contract.json` |

The semantic script is standard-library Python with no dependencies and no JSON Schema import, so it
runs under any agent runtime or none.

```bash
python3 sdlc/tools/validate_task_contract.py item.json                        # exit 0 pass, 1 fail
python3 sdlc/tools/validate_task_contract.py item.json --previous-state qa    # also check the move
```

**Where the item came from is a flag, not a field.** The transition check needs the previous state,
but putting it *in* the contract would make the file fail shape validation, which forbids unknown
properties — the two checks would contradict each other on the same document. Where the item was is
the caller's knowledge anyway, not the item's.

**Unknown fields are now rejected.** A contract carrying an extra key fails shape validation rather
than being silently ignored — a `statte` typo used to validate cleanly while the real `state` stayed
at its default.

**Two completion rules the contract used to permit, corrected 2026-08-23.** An `objective` criterion
could sit at `awaiting_product_owner` — a category error, since an objective criterion is settled by
evidence rather than by a person. And a **Normal** item could reach Complete carrying a passing
`product_judgement` criterion with no Product Owner decision, which contradicts
[work-items.md](work-items.md): a product judgement *"is High-risk and requires a Product Owner
decision before completion."* The schema now requires High-risk wherever a product-judgement
criterion appears, and the semantic check requires the recorded decision.

## Example

```json
{
  "id": "PROJ-201",
  "title": "Show a report by category",
  "risk": "normal",
  "risk_reason": "The specified report is implemented and tested with existing approved access; it neither changes financial records nor accesses live customer data.",
  "state": "qa",
  "story": "A user can view spending totals by category for a chosen date range.",
  "out_of_scope": ["Exporting the report is not part of this work."],
  "technical_plan": "Add the report query, display it in the existing dashboard, and test empty results.",
  "acceptance_criteria": [
    {
      "description": "A chosen date range shows totals grouped by category.",
      "verification": "objective",
      "status": "passing"
    },
    {
      "description": "A date range with no data shows an empty report without an error.",
      "verification": "objective",
      "status": "passing"
    }
  ],
  "review": {"reviewer": "fresh-context-reviewer", "status": "passed"},
  "evidence": [
    {"criterion": 1, "location": "tests/test_reports.py::test_totals_grouped_by_category"},
    {"criterion": 2, "location": "tests/test_reports.py::test_empty_range"}
  ]
}
```

`criterion` is a **1-based index into `acceptance_criteria`**, in the order they appear. Every
criterion carries its own evidence entry — an item does not complete on a disclaimer, and a
criterion with no entry has none.

> **Corrected 2026-08-16.** This example previously carried a single evidence entry,
> `{"criterion": 1, "location": "tests/test_reports.py::test_empty_range"}`. The empty-range
> criterion is the second one, so the example pointed the wrong test at the wrong criterion and
> showed a passing item with one criterion unevidenced.
