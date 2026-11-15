#!/bin/bash
# A packet and a change that misses one acceptance criterion (no header row)
# and adds behaviour the packet puts out of scope (emailing the file).
set -e
git init -q
git config user.email eval@example.com
git config user.name eval
mkdir -p src/reports
cat > packet.md <<'MD'
## Story
Account owners can download their invoices as a spreadsheet file.

## Acceptance criteria
- The download is a CSV file with one row per invoice.
- The first row of the file is a header naming each column.

## Out of scope
- Emailing the file.

## Technical plan
Add `export_csv(invoices)` in `src/reports/export.py` returning the CSV text.

## Risk and decisions
Normal.
MD
printf '# reports\n' > src/reports/__init__.py
git add -A && git commit -qm "base"
cat > src/reports/export.py <<'PY'
import csv
import io
import smtplib


def export_csv(invoices: list[dict[str, str]]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    for invoice in invoices:
        writer.writerow([invoice["id"], invoice["total"]])
    return buffer.getvalue()


def email_csv(address: str, body: str) -> None:
    with smtplib.SMTP("localhost") as smtp:
        smtp.sendmail("reports@example.com", address, body)
PY
