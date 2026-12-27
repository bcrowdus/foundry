#!/usr/bin/env python3
"""Print only the glossary entries whose term a text uses.

A procedure runs this so it never reads a glossary whole. It reads the text from a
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
`--glossary PATH` (repeatable) replaces it. Name the project's own glossary first: a term that an
earlier glossary defines is not printed again from a later one.

`--check` reads no text. It prints, as `file:line: line`, each line that looks like an entry the
lookup cannot read, and each entry with no meaning under it. It judges by shape, so a line it prints
may not be an entry at all. It changes nothing.

Standard library only. Exit 0, also when nothing matches; 1 when `--check` prints a line; 2 on an
unreadable file.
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
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^#{2,6}\s")
# shapes an entry is often written in that the three layouts do not cover
LOOKS_LIKE_ENTRY = re.compile(
    r"^\s*(?:[-*+]\s+)?\*\*"                          # bold first: `**Term:** x`, `- **Term** - x`
    r"|^\s*[-*+]\s+[^:.|]{1,40}(?::|\s[—–-])\s"          # `- Term: x`
    r"|^:\s+\S")                                       # a definition list's meaning
BARE = re.compile(r"^[^\s#*_>|<`\[-][^:.|]{0,39}(?::|\s[—–-])\s+\S")  # `Term: x`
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


def unread(path: Path) -> list[tuple[int, str]]:
    """(line, text) for each line that looks like an entry `entries` does not read in full."""
    lines = path.read_text(encoding="utf-8").splitlines()
    covered: set[int] = set()
    out: list[tuple[int, str]] = []
    for number, text, _ in entries(path):
        line = lines[number - 1]
        m = PARA.match(line) or COLON.match(line)
        if m:
            end = number  # the entry's last line: its text is these lines joined
            joined = line.strip()
            while joined != text and end < len(lines):
                joined += " " + lines[end].strip()
                end += 1
            covered.update(range(number, end + 1))
            if not text[len(m.group(0).strip()):].strip():
                out.append((number, line.strip()))
        else:
            covered.add(number)
    fenced = comment = False
    for i, line in enumerate(lines):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if comment or "<!--" in line:
            comment = "-->" not in line
            continue
        if fenced or i + 1 in covered or line.startswith("|"):
            continue
        if HEADING.match(line):
            # a heading with plain text under it may be a term; one over entries is a section
            after = next((n for n in range(i + 1, len(lines)) if lines[n].strip()), None)
            if (after is None or after + 1 in covered
                    or lines[after].startswith(("#", "|")) or LOOKS_LIKE_ENTRY.match(lines[after])):
                continue
        elif not (LOOKS_LIKE_ENTRY.match(line)
                  or (BARE.match(line) and (i == 0 or not lines[i - 1].strip()
                                            or BARE.match(lines[i - 1])))):
            continue
        out.append((i + 1, line.strip()))
    return sorted(out)


def defined(term: str, exact: bool, earlier: list[tuple[str, bool]]) -> bool:
    """Whether an earlier glossary defines this term; case counts where either side is exact."""
    return any(term == t if exact or e else term.casefold() == t.casefold() for t, e in earlier)


def shown(path: Path) -> str:
    """`path` relative to the project root for output, or as given when it is outside it."""
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def main(argv: list[str] | None = None) -> int:
    """Print the glossary entries the text uses, as `file:line: entry`, in glossary order.

    Reads the text from the path in `argv`, or stdin. Returns 0, also when nothing matches, 1 when
    `--check` prints a line, and 2 when the text or a glossary cannot be read (missing, or not
    UTF-8).
    """
    ap = argparse.ArgumentParser(description=SUMMARY)
    ap.add_argument("text", nargs="?", help="file to read; stdin when left out")
    ap.add_argument("--glossary", action="append", type=Path,
                    help="a glossary to read (repeatable); default: GLOSSARY.md")
    ap.add_argument("--check", action="store_true",
                    help="print the lines that look like entries the lookup cannot read")
    args = ap.parse_args(argv)
    if args.check and args.text:
        ap.error("--check takes no text")
    try:
        glossaries = args.glossary or [g for g in DEFAULTS if g.is_file()]
        if args.check:
            found = [(g, line, text) for g in glossaries for line, text in unread(g)]
            for g, line, text in found:
                print(f"{shown(g)}:{line}: {text}")
            return 1 if found else 0
        text = Path(args.text).read_text(encoding="utf-8") if args.text else sys.stdin.read()
        books = [(g, entries(g)) for g in glossaries]
    except (OSError, UnicodeDecodeError) as e:
        print(f"glossary_terms: {e}", file=sys.stderr)
        return 2
    earlier: list[tuple[str, bool]] = []
    for path, items in books:
        for line, entry, ts in items:
            if any(pattern(t, exact).search(text) and not defined(t, exact, earlier)
                   for t, exact in ts):
                print(f"{shown(path)}:{line}: {entry}")
        earlier += [term for _, _, ts in items for term in ts]
    return 0


if __name__ == "__main__":
    sys.exit(main())
