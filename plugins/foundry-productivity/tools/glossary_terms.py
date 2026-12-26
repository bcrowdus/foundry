#!/usr/bin/env python3
"""Print only the glossary entries whose term a text uses.

`procedures/in-laymans-terms.md` runs this so it never reads a glossary whole. It reads the text from a
path argument, or from stdin when there is none, and prints each matching entry once, as
`file:line: entry`, in glossary order.

Three layouts are read. The template's: a line `**Term**:` with the meaning on the lines below, up
to the next blank line or the next such line. A table row's term is its first cell, or the bold text in that cell
(`| **SLA** — Service Level |`); a header row (the row above a `|---` line) is no entry. A
paragraph entry starts `**Term** —` and runs to the next blank line. Its head, before the ` — `,
may hold more than one bold span with plain text between them (`**Invoice** (or
**bill**) —`, `**Question** and **Answer** —`): every bold span in the head is its own term, and
bold text after the dash is none. The head of a `**Term**:` entry is read the same way.

A term is cut like this: `*`, backticks and italic `_` are stripped; it is split on `,`, ` / `,
` vs ` and `→`, each side its own term; a parenthetical gives a second term (`SLA (Service Level
Agreement)` gives `SLA` and `Service Level Agreement`). Matching is on whole words and
ignores case, except that an all-capitals term (`API`) or a backticked code term (`main`)
matches only exactly.

The glossary defaults to `GLOSSARY.md` in the current working directory, which is the project root;
`--glossary PATH` (repeatable) replaces it. Standard library only. Exit 0, also
when nothing matches; 2 on an unreadable file.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULTS = [Path("GLOSSARY.md")]

PARA = re.compile(r"^(\*\*[^*]+\*\*(?:[^*—]*\*\*[^*]+\*\*)*[^*\w—]*)\s+—\s")
COLON = re.compile(r"^(\*\*[^*]+\*\*(?:[^*:]*\*\*[^*]+\*\*)*[^*\w:]*):(?:\s|$)")
SEP = re.compile(r"^\|\s*:?-{3,}")
BOLD = re.compile(r"\*\*(.+?)\*\*")
SPLIT = re.compile(r",|\s/\s|\svs\.?\s|→")
PAREN = re.compile(r"^(.*?)\s*\(([^()]*)\)\s*$")
MIN_TERM_LEN = 2
SUMMARY = "Print only the glossary entries whose term a text uses."


def first_cell(row: str) -> str:
    """The first cell of a Markdown table row; a `|` inside backticks or escaped is no border."""
    cell: list[str] = []
    tick, i = False, row.index("|") + 1
    while i < len(row):
        ch = row[i]
        if ch == "\\" and i + 1 < len(row):
            cell.append(row[i:i + 2])
            i += 2
            continue
        if ch == "`":
            tick = not tick
        elif ch == "|" and not tick:
            break
        cell.append(ch)
        i += 1
    return "".join(cell).strip()


def terms(raw: str) -> list[tuple[str, bool]]:
    """(term, exact) pairs from a term cell or bold text."""
    out: list[tuple[str, bool]] = []
    for raw_part in SPLIT.split(raw):
        part = raw_part.strip()
        m = PAREN.match(part)
        pieces = [m.group(1), m.group(2)] if m else [part]
        for piece in pieces:
            code = "`" in piece
            term = piece.replace("`", "").replace("*", "")
            term = re.sub(r"(?<!\w)_|_(?!\w)", "", term).strip(" .:")
            if len(term) < MIN_TERM_LEN:
                continue
            letters = [c for c in term if c.isalpha()]
            exact = code or (bool(letters) and all(c.isupper() for c in letters))
            out.append((term, exact))
    return out


def pattern(term: str, exact: bool) -> re.Pattern[str]:
    """A whole-word pattern for `term`, any run of spaces between words; case-blind unless exact."""
    body = r"\s+".join(re.escape(w) for w in term.split())
    return re.compile(r"(?<![\w])" + body + r"(?![\w])", 0 if exact else re.I)


def entries(path: Path) -> list[tuple[int, str, list[tuple[str, bool]]]]:
    """(line, entry text, terms) for every entry in one glossary."""
    lines = path.read_text(encoding="utf-8").splitlines()
    found: list[tuple[int, str, list[tuple[str, bool]]]] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("|") and not SEP.match(line):
            header = i + 1 < len(lines) and SEP.match(lines[i + 1])
            if not header:
                cell = first_cell(line)
                bold = BOLD.search(cell)
                found.append((i + 1, line.strip(), terms(bold.group(1) if bold else cell)))
            i += 1
            continue
        para = PARA.match(line)
        m = para or COLON.match(line)
        if m:
            j = i
            while (j + 1 < len(lines) and lines[j + 1].strip()
                   # a `**Note**:` line is part of a `**Term** —` entry, not the next entry
                   and (para or not COLON.match(lines[j + 1]))):
                j += 1
            head = [t for span in BOLD.findall(m.group(1)) for t in terms(span)]
            found.append((i + 1, " ".join(ln.strip() for ln in lines[i:j + 1]), head))
            i = j + 1
            continue
        i += 1
    return found


def shown(path: Path) -> str:
    """`path` relative to the project root for output, or as given when it is outside it."""
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def main(argv: list[str] | None = None) -> int:
    """Print the glossary entries the text uses, as `file:line: entry`, in glossary order.

    Reads the text from the path in `argv`, or stdin. Returns 0, also when nothing matches, and 2
    when the text or a glossary cannot be read (missing, or not UTF-8).
    """
    ap = argparse.ArgumentParser(description=SUMMARY)
    ap.add_argument("text", nargs="?", help="file to read; stdin when left out")
    ap.add_argument("--glossary", action="append", type=Path,
                    help="a glossary to read (repeatable); default: GLOSSARY.md")
    args = ap.parse_args(argv)
    try:
        text = Path(args.text).read_text(encoding="utf-8") if args.text else sys.stdin.read()
        books = [(g, entries(g)) for g in (args.glossary or [g for g in DEFAULTS if g.is_file()])]
    except (OSError, UnicodeDecodeError) as e:
        print(f"glossary_terms: {e}", file=sys.stderr)
        return 2
    for path, items in books:
        for line, entry, ts in items:
            if any(pattern(t, exact).search(text) for t, exact in ts):
                print(f"{shown(path)}:{line}: {entry}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
