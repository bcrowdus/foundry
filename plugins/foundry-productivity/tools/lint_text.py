#!/usr/bin/env python3
"""Check text written for a reader before the cold checker reads it.

`procedures/write-for-reader.md` step 4 runs this on the writer's draft. It catches the faults a
script can see, so fewer reach the checker:

- a sentence over 20 words (writing rule 16). A backticked span is one word, a token with no letter
  or digit (a lone dash) is skipped, and a sentence ends only at a full stop, `?` or `!` before a
  space or the end of the paragraph, so `config.json` stays one word;
- a sentence said twice, word for word (writing rule 24);
- a backticked name with fewer than 4 plain words beside it in its sentence (writing rule 13);
- a bare code: `§4.2`, `Q13`, `row 6` (writing rule 13);
- a word from the plain-word table (writing rule 22).

The plain-word table is read, not typed here: every table headed `| Not | Say |` in the plugin's
`writing-rules.md`, and in each rules file named after the text, which is how a project's
`WRITING-RULES.md` adds its own rows. The words are listed once.

Usage, with Python 3 and nothing else installed:

  python3 tools/lint_text.py FILE [RULES_FILE ...]

It prints one line per fault, `FILE:LINE: fault`, and exits 1 when there is any; it prints one `ok`
line and exits 0 when the text is clean; it exits 2 when a file cannot be read.

Front matter, fenced code, headings, table rows and HTML comments are not checked: they are not
sentences. Rewritten on 2026-11-15 from the `dts7x-tooling` project's `scripts/lint_summary.py`,
which imports that project's own package, to the standard library.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

WRITING_RULES = Path(__file__).resolve().parent.parent / "writing-rules.md"

SENTENCE_CAP = 20
#: Fewer plain words than this beside a backticked name, in its sentence, is a fault.
BESIDE_A_NAME = 4

SPAN = re.compile(r"`[^`\n]+`")
#: A sentence ends at `.`, `?` or `!` followed by white space.
END = re.compile(r"(?<=[.?!])\s+")
CODES = re.compile(r"§\s?\d+(?:\.\d+)*|\bQ\d+\b|\brow \d+\b", re.I)
COMMENT = re.compile(r"<!--.*?-->", re.S)
TABLE_HEAD = re.compile(r"^\|\s*Not\s*\|\s*Say\s*\|\s*$")
TABLE_ROW = re.compile(r"^\|([^|]+)\|[^|]+\|\s*$")
#: A line that starts a new paragraph of its own: a list item.
ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
USAGE = "usage: lint_text.py FILE [RULES_FILE ...]"


def plain_word_table(rules: Path) -> list[str]:
    """The *Not* column of every `| Not | Say |` table in a rules file, one word per entry."""
    words: list[str] = []
    in_table = False
    for line in COMMENT.sub("", rules.read_text(encoding="utf-8")).splitlines():
        line = line.strip()
        if TABLE_HEAD.match(line):
            in_table = True
            continue
        if not in_table:
            continue
        row = TABLE_ROW.match(line)
        if not row:
            in_table = False
            continue
        cell = row.group(1).strip()
        if set(cell) <= set("-: "):
            continue
        words += [w.strip() for w in cell.split(",") if w.strip()]
    return words


def paragraphs(text: str) -> list[tuple[int, str]]:
    """Each paragraph of running text, with the line it starts on.

    A list item starts a paragraph of its own. Front matter, fenced code, headings, table rows and
    HTML comments are left out. A comment's lines are blanked rather than removed, so line numbers
    stay true.
    """
    text = COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    lines = text.splitlines()
    out: list[tuple[int, str]] = []
    current: list[str] = []
    start = 0
    fenced = False
    in_front = bool(lines) and lines[0].strip() == "---"

    def close() -> None:
        if current:
            out.append((start, " ".join(current)))
            current.clear()

    for number, raw in enumerate(lines, 1):
        line = raw.strip()
        if in_front:
            if number > 1 and line == "---":
                in_front = False
            continue
        if line.startswith("```") or line.startswith("~~~"):
            close()
            fenced = not fenced
            continue
        if fenced or not line or line.startswith(("#", "|")):
            close()
            continue
        if ITEM.match(raw):
            close()
            line = ITEM.sub("", raw).strip()
        if not current:
            start = number
        current.append(line.lstrip("> ").strip())
    close()
    return out


def _masked(text: str) -> tuple[str, list[str]]:
    """The text with each backticked span replaced by a placeholder, and the spans in order."""
    spans: list[str] = []

    def keep(m: re.Match) -> str:
        spans.append(m.group(0))
        return f"\x00{len(spans) - 1}\x00"

    return SPAN.sub(keep, text), spans


def _unmask(text: str, spans: list[str]) -> str:
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def sentences(paragraph: str) -> list[str]:
    """Each sentence of one paragraph."""
    masked, spans = _masked(paragraph)
    return [_unmask(s.strip(), spans) for s in END.split(masked) if s.strip()]


def _tokens(sentence: str) -> tuple[list[str], int]:
    """The plain words of the sentence (no backticked span, no lone punctuation), and the number
    of backticked spans."""
    masked, spans = _masked(sentence)
    plain = [t for t in masked.split() if "\x00" not in t and re.search(r"\w", t)]
    return plain, len(spans)


def lint(text: str, table: list[str]) -> list[tuple[int, str]]:
    """Every fault the script can see, each with the line its paragraph starts on."""
    faults: list[tuple[int, str]] = []
    said: dict[str, int] = {}
    for line, paragraph in paragraphs(text):
        for s in sentences(paragraph):
            plain, spans = _tokens(s)
            if len(plain) + spans > SENTENCE_CAP:
                faults.append((line, f"a sentence of {len(plain) + spans} words, over "
                                     f"{SENTENCE_CAP}: {s[:60]!r}"))
            key = " ".join(s.split())
            if key in said:
                faults.append((line, f"a sentence said twice (also at line {said[key]}): "
                                     f"{s[:60]!r}"))
            else:
                said[key] = line
            if spans and len(plain) < BESIDE_A_NAME:
                names = ", ".join(SPAN.findall(s))
                faults.append((line, f"{names} has {len(plain)} plain words beside it, fewer "
                                     f"than {BESIDE_A_NAME}: {s[:60]!r}"))
        outside_code, _ = _masked(paragraph)
        for code in CODES.findall(outside_code):
            faults.append((line, f"a bare code {code!r}; say what it means"))
        for word in table:
            if re.search(rf"\b{re.escape(word)}s?\b", outside_code, re.I):
                faults.append((line, f"{word!r} is in the plain-word table; use the plain word"))
    return faults


def main(argv: list[str]) -> int:
    if not argv:
        print(USAGE)
        return 2
    target, extra = Path(argv[0]), [Path(a) for a in argv[1:]]
    try:
        text = target.read_text(encoding="utf-8")
        table: list[str] = []
        for rules in [WRITING_RULES, *extra]:
            table += plain_word_table(rules)
    except OSError as exc:
        print(f"lint_text.py: cannot read {exc.filename}: {exc.strerror}")
        return 2
    faults = lint(text, table)
    for line, fault in faults:
        print(f"{target}:{line}: {fault}")
    if not faults:
        print(f"ok    {target}: no fault a script can see")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
