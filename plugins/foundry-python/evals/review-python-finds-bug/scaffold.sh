#!/bin/bash
# One module with a real defect (a mutable default argument shared between
# calls) beside a function that is correct as it stands.
set -e
mkdir -p src/billing
touch src/billing/__init__.py
cat > src/billing/invoice.py <<'PY'
from decimal import Decimal


def add_line(
    item: str, amount: Decimal, lines: list[tuple[str, Decimal]] = []
) -> list[tuple[str, Decimal]]:
    lines.append((item, amount))
    return lines


def invoice_total(lines: list[tuple[str, Decimal]]) -> Decimal:
    if not lines:
        return Decimal("0")
    return sum((amount for _, amount in lines), Decimal("0"))
PY
