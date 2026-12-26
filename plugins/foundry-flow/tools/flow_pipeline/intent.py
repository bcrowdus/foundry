"""Read a drop's documents: front matter, `## Done when` boxes, and the written `## Proof`."""

from __future__ import annotations

import re
from dataclasses import dataclass

FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)
BOX = re.compile(r"^\s*- \[([ xX])\] (.*)$")
BLOCK_START = re.compile(r"^\s*(?:[-*+] |\d+[.)] |#|>|```)")
SPAN = re.compile(r"`([^`]+)`")
FENCE = re.compile(r"^(`{3,})")


def front_matter(text: str) -> dict[str, str]:
    """The `key: value` lines between the opening `---` fences."""
    match = FRONT.match(text)
    if not match:
        return {}
    pairs = (line.partition(":") for line in match.group(1).splitlines())
    return {key.strip(): value.strip() for key, sep, value in pairs if sep}


def outside_fences(lines: list[str]) -> list[bool]:
    """For each line, whether it is outside every backtick code fence."""
    flags: list[bool] = []
    fence = ""
    for line in lines:
        match = FENCE.match(line)
        if fence:
            flags.append(False)
            closing = line.strip()
            if closing == "`" * len(closing) and len(closing) >= len(fence):
                fence = ""
        elif match:
            flags.append(False)
            fence = match.group(1)
        else:
            flags.append(True)
    return flags


def section_span(text: str, heading: str) -> tuple[int, int] | None:
    """Where `## heading` starts and ends, ignoring headings inside code fences."""
    lines = text.splitlines(keepends=True)
    outside = outside_fences(lines)
    start = next((i for i, line in enumerate(lines)
                  if outside[i] and line.rstrip() == f"## {heading}"), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines))
                if outside[i] and lines[i].startswith("## ")), len(lines))
    return len("".join(lines[:start])), len("".join(lines[:end]))


def section(text: str, heading: str) -> str | None:
    span = section_span(text, heading)
    return None if span is None else text[span[0]:span[1]]


@dataclass(frozen=True)
class Box:
    """One `## Done when` box. `command` is its last backticked span; None for a manual box."""

    text: str
    command: str | None
    manual: bool
    ticked: bool


def boxes(intent: str) -> list[Box]:
    found: list[tuple[bool, list[str]]] = []
    current: list[str] | None = None
    for line in (section(intent, "Done when") or "").splitlines():
        match = BOX.match(line)
        if match:
            current = [match.group(2)]
            found.append((match.group(1) != " ", current))
        elif current is not None and line.strip() and not BLOCK_START.match(line):
            current.append(line)
        else:
            current = None
    result = []
    for ticked, lines in found:
        text = " ".join(" ".join(lines).split())
        manual = text.startswith("manual:")
        spans = SPAN.findall(text)
        result.append(Box(text, None if manual or not spans else spans[-1], manual, ticked))
    return result


PROOF_HEAD = re.compile(r"^Written by the proof runner for `([a-z]+-\d{3})` at commit "
                        r"`([0-9a-f]{40,64})`")


@dataclass
class ProofBlock:
    text: str
    exit: int | None = None
    result: str | None = None


@dataclass(frozen=True)
class Proof:
    drop: str | None
    commit: str | None
    blocks: tuple[ProofBlock, ...]


def read_proof(test: str) -> Proof | None:
    """The `## Proof` section the proof runner wrote; None when there is no section."""
    body = section(test, "Proof")
    if body is None:
        return None
    drop = commit = None
    blocks: list[ProofBlock] = []
    lines = body.splitlines()
    for line, outside in zip(lines, outside_fences(lines)):
        if not outside:
            continue
        head = PROOF_HEAD.match(line)
        if head and commit is None:
            drop, commit = head.group(1), head.group(2)
        elif re.match(r"^### \d+\. ", line):
            blocks.append(ProofBlock(line.split(". ", 1)[1]))
        elif blocks and blocks[-1].exit is None and re.match(r"^- exit: -?\d+$", line):
            blocks[-1].exit = int(line.split(": ")[1])
        elif blocks and blocks[-1].result is None and line.startswith("- result: "):
            blocks[-1].result = line[len("- result: "):]
    return Proof(drop, commit, tuple(blocks))
