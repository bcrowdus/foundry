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

    def run_args(self, books: list[str], *args: str, text: str = "") -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as tmp:
            flags = []
            for n, entries in enumerate(books):
                path = Path(tmp) / f"{n}.md"
                path.write_text(entries, "utf-8")
                flags += ["--glossary", str(path)]
            done = subprocess.run([sys.executable, str(SCRIPT), *flags, *args], input=text,
                                  capture_output=True, text=True, check=False)
            return done.returncode, done.stdout

    def test_the_first_glossary_to_define_a_term_wins(self) -> None:
        mine = "**Gate**:\nMy own gate.\n"
        theirs = "**gate**:\nTheirs.\n\n**Drop**:\nA change.\n"
        _, out = self.run_args([mine, theirs], text="the gate of a drop")
        self.assertIn("My own gate.", out)
        self.assertNotIn("Theirs.", out)
        self.assertIn("A change.", out)

    def test_an_exact_name_is_not_hidden_by_a_plain_word(self) -> None:
        _, out = self.run_args(["**done**:\nFinished.\n", "**`Done`**:\nA status.\n"],
                               text="done, then Done")
        self.assertIn("A status.", out)

    def test_check_names_entries_it_cannot_read(self) -> None:
        for entry in ("**Term:** colon inside.", "- **Term**: in a list.", "- Term: bare.",
                      "Term: plain.", "**Term** - hyphen.", "### Term\n\nA heading entry.",
                      "**Term**:\n\nMeaning after a gap."):
            with self.subTest(entry=entry):
                code, out = self.run_args([f"# Glossary\n\n{entry}\n"], "--check")
                self.assertEqual(code, 1, out)
                self.assertIn("Term", out)

    def test_check_passes_the_layouts_it_reads(self) -> None:
        self.assertEqual(self.run_args([GLOSSARY], "--check"), (0, ""))
        shipped = SCRIPT.parents[2] / "foundry-flow" / "templates" / "pipeline" / "GLOSSARY.md"
        self.assertEqual(self.run_args([shipped.read_text("utf-8")], "--check"), (0, ""))

    def test_table_rows_still_read(self) -> None:
        self.assertIn("A promise.", self.run_on("our SLA"))


if __name__ == "__main__":
    unittest.main()
