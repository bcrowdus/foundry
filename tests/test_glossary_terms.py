"""The glossary script reads the template's layout and table rows."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = (Path(__file__).resolve().parent.parent / "plugins" / "foundry-productivity" / "tools"
          / "glossary_terms.py")
GLOSSARY = """# Glossary

**Release**:
A tagged snapshot
of the project.
_Avoid_: sprint

**Pin**:
A checkout.
**Gate**:
A command that must pass.

| Term | Meaning |
|---|---|
| SLA | A promise. |
"""


class Layouts(unittest.TestCase):
    def run_on(self, text: str, entries: str = GLOSSARY) -> str:
        with tempfile.TemporaryDirectory() as tmp:
            glossary = Path(tmp) / "GLOSSARY.md"
            glossary.write_text(entries, "utf-8")
            return subprocess.run([sys.executable, str(SCRIPT), "--glossary", str(glossary)],
                                  input=text, capture_output=True, text=True, check=True).stdout

    def test_term_on_its_own_line(self) -> None:
        out = self.run_on("the release")
        self.assertIn("A tagged snapshot of the project.", out)
        self.assertNotIn("Pin", out)

    def test_an_entry_ends_where_the_next_begins(self) -> None:
        out = self.run_on("a pin")
        self.assertIn("A checkout.", out)
        self.assertNotIn("must pass", out)

    def test_a_note_line_stays_inside_a_dash_entry(self) -> None:
        out = self.run_on("a lock", "**Lock** \u2014 one holder.\n**Note**: released on exit.\n")
        self.assertIn("one holder. **Note**: released on exit.", out)

    def test_table_rows_still_read(self) -> None:
        self.assertIn("A promise.", self.run_on("our SLA"))


if __name__ == "__main__":
    unittest.main()
