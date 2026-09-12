#!/usr/bin/env python3
"""Semantic checks for a work item's task contract.

The JSON Schema at `../docs/sdlc/task-contract.schema.json` decides shape: which fields exist,
what they may contain, and the state-specific requirements it can express. This script decides the
rules a schema cannot state cleanly — whether the *content* of one field is consistent with another,
and whether a state was reached by a legitimate route.

Standard library only, and no import of the schema library: this runs anywhere a consuming project
or an orchestrator runs, under any agent runtime. Validate shape first with any JSON Schema
implementation, then run this.

Run:  python3 validate_task_contract.py <contract.json> [more.json ...]
      python3 validate_task_contract.py <contract.json> --previous-state qa
      cat contract.json | python3 validate_task_contract.py -

Exit code 0 when every contract passes, 1 when any fails, 2 on a usage or parse error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# The board is a directed graph, not a set of labels. A state reached from nowhere is how an item
# arrives at Complete having skipped the review that Complete is supposed to attest to.
LEGITIMATE_PREDECESSORS: dict[str, set[str]] = {
    "backlog": set(),
    "architecture": {"backlog", "development", "code_review", "qa", "product_owner_decision"},
    "development": {"architecture", "code_review", "qa", "product_owner_decision"},
    "code_review": {"development", "product_owner_decision"},
    "qa": {"code_review", "product_owner_decision"},
    "product_owner_decision": {
        "backlog", "architecture", "development", "code_review", "qa",
    },
    "complete": {"qa"},
}

OBJECTIVE = "objective"
PRODUCT_JUDGEMENT = "product_judgement"


def check(contract: dict, *, previous_state: str | None = None) -> list[str]:
    """Return one message per semantic violation. An empty list means the contract is consistent."""
    problems: list[str] = []
    criteria = contract.get("acceptance_criteria") or []
    evidence = contract.get("evidence") or []
    state = contract.get("state")

    # 1. Evidence points at criteria by 1-based index. An out-of-range pointer is evidence for
    #    something that does not exist, which reads as coverage in every report that counts rows.
    covered: set[int] = set()
    for entry in evidence:
        index = entry.get("criterion")
        if not isinstance(index, int):
            continue
        if not 1 <= index <= len(criteria):
            problems.append(
                f"evidence points at criterion {index}, but the item has {len(criteria)}"
            )
        else:
            covered.add(index)

    # 2. At Complete, every objectively-verified criterion carries evidence. A criterion the
    #    Product Owner judged is exempt — its verification is a decision, not an artefact.
    if state == "complete":
        for position, criterion in enumerate(criteria, start=1):
            if criterion.get("verification") == OBJECTIVE and position not in covered:
                problems.append(
                    f"criterion {position} is objectively verified and Complete, with no evidence"
                )
            if criterion.get("verification") == PRODUCT_JUDGEMENT and (
                criterion.get("status") == "awaiting_product_owner"
            ):
                problems.append(
                    f"criterion {position} still awaits the Product Owner, but the item is Complete"
                )

    # 3. A High-risk item that reached Complete records how the decision was resolved. So does any
    #    item carrying a product-judgement criterion: work-items.md makes that High-risk precisely
    #    because a person has to answer it, and "passing" is not that answer.
    judged = [
        position
        for position, criterion in enumerate(criteria, start=1)
        if criterion.get("verification") == PRODUCT_JUDGEMENT
    ]
    if state == "complete" and (contract.get("risk") == "high_risk" or judged):
        decision = contract.get("product_owner_decision") or {}
        if decision.get("status") != "recorded":
            reason = (
                f"criterion {judged[0]} needs a product judgement"
                if judged
                else "the item is High-risk"
            )
            problems.append(
                f"Complete with no recorded Product Owner decision, but {reason}"
            )

    # 4. An open decision and a moving item are contradictory: the point of the gate is that work
    #    stops at it.
    decision = contract.get("product_owner_decision") or {}
    if decision.get("status") == "open" and state not in {"product_owner_decision", "backlog"}:
        problems.append(
            f"Product Owner decision is open while the item sits in '{state}' — "
            "an open decision holds the item at product_owner_decision"
        )

    # 5. State transitions, when the caller supplies where the item came from.
    if previous_state is not None and state is not None:
        allowed = LEGITIMATE_PREDECESSORS.get(state, set())
        if previous_state != state and previous_state not in allowed:
            problems.append(
                f"'{previous_state}' → '{state}' is not a legitimate transition; "
                f"'{state}' is reachable from {sorted(allowed) or 'nothing'}"
            )

    return problems


def _load(argument: str) -> tuple[str, dict]:
    if argument == "-":
        return "<stdin>", json.loads(sys.stdin.read())
    path = Path(argument)
    return str(path), json.loads(path.read_text())


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("contracts", nargs="+", metavar="CONTRACT",
                        help="paths to contract JSON files, or '-' for stdin")
    # Where the item came from is the caller's knowledge, not the document's. Keeping it out of the
    # file is what lets the same file pass shape validation, which forbids unknown properties.
    parser.add_argument("--previous-state", default=None,
                        help="the state this item moved from, to check the transition")
    args = parser.parse_args(argv)

    failed = False
    for argument in args.contracts:
        try:
            name, contract = _load(argument)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"✘ {argument}: {exc}", file=sys.stderr)
            return 2
        problems = check(contract, previous_state=args.previous_state)
        if problems:
            failed = True
            print(f"✘ {name}: {len(problems)} problem(s)")
            for problem in problems:
                print(f"  • {problem}")
        else:
            print(f"✔ {name}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
