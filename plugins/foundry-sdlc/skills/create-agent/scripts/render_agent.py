#!/usr/bin/env python3
"""Render an SDLC role-agent template deterministically.

`create-agent` used to ask the model to interpret the templates by hand. Rendering conditionals,
YAML lists, and numbering is deterministic work, and a model doing it by hand produces a slightly
different agent on each run and in each project — the opposite of what a standards framework is for.

**Not a Jinja2 implementation, and deliberately not one.** The templates use exactly three
constructs, so this supports exactly those and rejects everything else loudly:

    {{ name }}                      substitute a variable
    {% if expr %} … {% endif %}     include a block when expr is true
    {% if expr %} … {% else %} … {% endif %}

`expr` is a variable name, or two names joined by a single `and` or `or`, optionally negated with
`not`. Nesting works. An unknown variable, an unknown construct, or an unbalanced block is an error
rather than a silently empty string — a template defect must fail here, not surface as a malformed
agent three projects later.

Standard library only: a Claude Code plugin has no install step that could `pip install` anything,
so a third-party dependency would mean every consumer installing it by hand.

Run:  python3 render_agent.py <template.jinja2> --var name=value [--var ...]
      python3 render_agent.py <template.jinja2> --json '{"name": true}'
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VARIABLE_RE = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
BLOCK_RE = re.compile(r"\{%\s*(.*?)\s*%\}")
CONDITION_RE = re.compile(
    r"^(?:(?P<not1>not)\s+)?(?P<left>[A-Za-z_][A-Za-z0-9_]*)"
    r"(?:\s+(?P<op>and|or)\s+(?:(?P<not2>not)\s+)?(?P<right>[A-Za-z_][A-Za-z0-9_]*))?$"
)


class TemplateError(Exception):
    """A defect in the template or in the variables supplied for it."""


def _truth(name: str, negate: bool, variables: dict[str, object]) -> bool:
    if name not in variables:
        raise TemplateError(f"condition references undefined variable '{name}'")
    value = bool(variables[name])
    return not value if negate else value


def evaluate(expression: str, variables: dict[str, object]) -> bool:
    match = CONDITION_RE.match(expression)
    if match is None:
        raise TemplateError(
            f"unsupported condition {expression!r}: use NAME, 'not NAME', or two names "
            "joined by a single 'and' or 'or'"
        )
    left = _truth(match["left"], bool(match["not1"]), variables)
    if match["op"] is None:
        return left
    right = _truth(match["right"], bool(match["not2"]), variables)
    return (left and right) if match["op"] == "and" else (left or right)


def _substitute(text: str, variables: dict[str, object]) -> str:
    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in variables:
            raise TemplateError(f"template references undefined variable '{name}'")
        return str(variables[name])

    return VARIABLE_RE.sub(replace, text)


def render(template: str, variables: dict[str, object]) -> str:
    """Render the template, or raise TemplateError naming the defect."""
    out: list[str] = []
    # Each frame is (emitting_here, any_branch_taken_yet, else_seen). The second element makes
    # `else` decidable without re-evaluating the condition; the third rejects a second `else`,
    # which would otherwise render as a silently dropped block.
    stack: list[tuple[bool, bool, bool]] = []
    position = 0

    def emitting() -> bool:
        return all(frame[0] for frame in stack)

    for block in BLOCK_RE.finditer(template):
        if emitting():
            out.append(_substitute(template[position:block.start()], variables))
        position = block.end()
        directive = block.group(1)

        if directive.startswith("if "):
            taken = evaluate(directive[3:].strip(), variables) if emitting() else False
            stack.append((taken, taken, False))
        elif directive == "else":
            if not stack:
                raise TemplateError("'else' with no open 'if'")
            _, taken_before, else_seen = stack[-1]
            if else_seen:
                raise TemplateError("a second 'else' in one 'if' block")
            stack[-1] = (not taken_before, True, True)
        elif directive == "endif":
            if not stack:
                raise TemplateError("'endif' with no open 'if'")
            stack.pop()
        else:
            raise TemplateError(f"unsupported directive {{% {directive} %}}")

    if stack:
        raise TemplateError(f"{len(stack)} unclosed 'if' block(s)")
    if emitting():
        out.append(_substitute(template[position:], variables))

    # A conditional that spans whole lines leaves the newline that preceded its marker, so a
    # skipped block collapses to a run of blank lines. Markdown and YAML both care.
    return re.sub(r"\n{3,}", "\n\n", "".join(out))


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("template", type=Path)
    parser.add_argument("--var", action="append", default=[], metavar="NAME=VALUE",
                        help="'true'/'false' become booleans; anything else stays a string")
    parser.add_argument("--json", dest="json_vars", help="variables as a JSON object")
    parser.add_argument("--out", type=Path, help="write here instead of stdout")
    args = parser.parse_args(argv)

    variables: dict[str, object] = {}
    if args.json_vars:
        variables.update(json.loads(args.json_vars))
    for pair in args.var:
        if "=" not in pair:
            parser.error(f"--var expects NAME=VALUE, got {pair!r}")
        name, _, value = pair.partition("=")
        variables[name] = {"true": True, "false": False}.get(value.lower(), value)

    try:
        rendered = render(args.template.read_text(), variables)
    except TemplateError as exc:
        print(f"✘ {args.template}: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"✘ {exc}", file=sys.stderr)
        return 2

    if args.out:
        args.out.write_text(rendered)
        print(f"✔ wrote {args.out}")
    else:
        sys.stdout.write(rendered)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
