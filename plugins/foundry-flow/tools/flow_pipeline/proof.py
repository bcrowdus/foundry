"""Run each `## Done when` command and write the drop's `test.md` `## Proof`.

Usage, from the project root: `python3 -m pipelines.flow.tools.proof drop-NNN`

It refuses (exit 2) while anything outside `pipelines/flow/drops/` is uncommitted, post office
entries apart, so the commit it records is the code that ran. A `manual:` box is not run; its `result:` line is kept while the box
text is unchanged. Exit 0 when every other box has a command that passed, else 1.
"""

from __future__ import annotations

import os
import re
import signal
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import config, git, intent, post

ROOT = Path(__file__).resolve().parents[3]
TIMEOUT_SECONDS = 600
KEEP_WHOLE, HEAD_LINES, TAIL_LINES = 60, 20, 40


class Refused(Exception):
    """The proof cannot be written; nothing was changed."""


def run_command(command: str, root: Path, timeout: int = TIMEOUT_SECONDS) -> tuple[int, str]:
    """The command's exit code and merged output; exit -1 when it had to be stopped."""
    proc = subprocess.Popen(["/bin/sh", "-c", command], cwd=root, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, start_new_session=True)
    try:
        output, _ = proc.communicate(timeout=timeout)
        return proc.returncode, output.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        try:
            output, _ = proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            output = b""
        return -1, output.decode("utf-8", errors="replace") + f"\nstopped after {timeout} s"
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)


def trim(output: str) -> str:
    lines = output.rstrip("\n").splitlines()
    if len(lines) > KEEP_WHOLE:
        cut = len(lines) - HEAD_LINES - TAIL_LINES
        lines = [*lines[:HEAD_LINES], f"[... {cut} lines cut ...]", *lines[-TAIL_LINES:]]
    return "\n".join(lines)


def find_drop(root: Path, drop: str) -> Path:
    found = sorted(p for p in (root / config.DROPS).glob(f"{drop}-*") if p.is_dir())
    if len(found) != 1:
        raise Refused(f"{len(found)} folders match {config.DROPS.as_posix()}/{drop}-*")
    return found[0]


def write(root: Path, drop: str) -> list[str]:
    """Run the boxes, rewrite `## Proof`, and return one verdict per box."""
    folder = find_drop(root, drop)
    documents = config.DROPS.as_posix() + "/"
    loose = sorted(p for p in set(git.uncommitted(root))
                   if not p.startswith(documents) and not post.is_entry(p))
    if loose:
        raise Refused("uncommitted outside the drops' documents: " + ", ".join(loose))
    test_file = folder / "test.md"
    try:
        test = test_file.read_text("utf-8")
        boxes = intent.boxes((folder / "intent.md").read_text("utf-8"))
    except (OSError, UnicodeDecodeError) as exc:
        raise Refused(f"cannot read intent.md and test.md: {exc}") from exc
    commit = git.out(root, "rev-parse", "HEAD").strip()
    old = intent.read_proof(test)
    kept = {b.text: b.result for b in old.blocks if b.result is not None} if old else {}
    when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    out = ["## Proof", "",
           f"Written by the proof runner for `{drop}` at commit `{commit}`, {when}.",
           "Generated: edit only the `result:` line of a `manual:` box."]
    verdicts = []
    for number, box in enumerate(boxes, 1):
        out += ["", f"### {number}. {box.text}"]
        if box.manual:
            out.append(f"- result: {kept.get(box.text, 'not run')}")
            verdicts.append("MANUAL")
        elif box.command is None:
            out.append("- command: none")
            verdicts.append("NO COMMAND")
        else:
            code, output = run_command(box.command, root)
            output = trim(output)
            longest = max((len(r) for r in re.findall(r"`+", output)), default=0)
            fence = "`" * max(3, longest + 1)
            out += [f"- command: `{box.command}`", f"- exit: {code}", "", f"{fence}text"]
            out += [*([output] if output else []), fence]
            verdicts.append("PASS" if code == 0 else f"FAIL rc={code}")
    proof = "\n".join(out) + "\n"
    span = intent.section_span(test, "Proof")
    if span is None:
        text = test.rstrip("\n") + "\n\n" + proof
    else:
        rest = test[span[1]:]
        text = test[:span[0]] + proof + ("\n" + rest if rest else "")
    test_file.write_text(text, "utf-8")
    return verdicts


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1 or not re.fullmatch(r"(?:drop|card)-\d{3}", args[0]):
        print("usage: python3 -m pipelines.flow.tools.proof drop-NNN", file=sys.stderr)
        return 2
    try:
        verdicts = write(root, args[0])
    except (Refused, git.GitError) as exc:
        print(f"proof: refused: {exc}", file=sys.stderr)
        return 2
    for number, verdict in enumerate(verdicts, 1):
        print(f"{number}. {verdict}")
    return 0 if verdicts and all(v in ("PASS", "MANUAL") for v in verdicts) else 1


if __name__ == "__main__":
    sys.exit(main())
