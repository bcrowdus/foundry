"""The change pipeline, installed into a throwaway repository and driven end to end."""

from __future__ import annotations

import contextlib
import io
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent / "plugins" / "foundry-flow"


class Pipeline(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.assertEqual(self.install().returncode, 0)
        self.commit("pipeline")

    def git(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", "-C", str(self.root), *args], capture_output=True,
                              text=True, check=True)

    def commit(self, message: str) -> None:
        self.git("add", "-A")  # a throwaway repository: everything in it is this test's
        self.git("commit", "-q", "-m", message)

    def install(self, *flags: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(PLUGIN / "tools" / "install.py"),
                               str(self.root), *flags], capture_output=True, text=True)

    def run_module(self, module: str, *args: str) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
        return subprocess.run([sys.executable, "-m", f"flow_pipeline.{module}", *args],
                              cwd=self.root, capture_output=True, text=True, env=env)

    def write(self, name: str, text: str) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, "utf-8")

    def set_field(self, folder: str, key: str, value: str) -> None:
        path = self.root / folder / "intent.md"
        path.write_text(re.sub(rf"^{key}:.*$", f"{key}: {value}", path.read_text(), count=1,
                               flags=re.M))

    def new(self) -> str:
        folder = self.run_module("drops", "new", "add-export").stdout.strip()
        self.assertEqual(folder, "pipelines/flow/drops/drop-001-add-export")
        intent = self.root / folder / "intent.md"
        text = intent.read_text().split("## Done when")[0]
        intent.write_text(text + "## Done when\n\n- [ ] the file exists: `test -f export.txt`\n")
        return folder

    def check(self) -> subprocess.CompletedProcess[str]:
        return self.run_module("drops", "check")

    def test_a_drop_from_intent_to_done(self) -> None:
        folder = self.new()
        self.assertEqual(self.check().returncode, 0, self.check().stderr)

        self.set_field(folder, "status", "Planned")
        self.assertIn("no plan.md", self.check().stderr)
        self.write(f"{folder}/plan.md", "# Plan\n")
        self.assertEqual(self.check().returncode, 0, self.check().stderr)

        self.set_field(folder, "status", "Building")
        problems = self.check().stderr
        self.assertIn("no `adr:`", problems)
        self.assertIn("audit:", problems)
        self.set_field(folder, "audit", "no")
        self.set_field(folder, "adr", "0001")
        self.assertIn("adr 0001: 0 files", self.check().stderr)
        self.write("docs/adr/0001-export.md", "---\nstatus: proposed\n---\n")
        self.assertEqual(self.check().returncode, 0, self.check().stderr)

        self.write("export.txt", "x\n")
        self.set_field(folder, "status", "Testing")
        self.write(f"{folder}/test.md", "# Test\n\n## Reviews\n\n## Proof\n")
        self.commit("build")
        proof = self.run_module("proof", "drop-001")
        self.assertEqual(proof.returncode, 0, proof.stdout + proof.stderr)
        self.set_field(folder, "status", "Tested")
        self.commit("tested")
        self.assertEqual(self.check().returncode, 0, self.check().stderr)

        self.set_field(folder, "status", "Done")
        intent = self.root / folder / "intent.md"
        intent.write_text(intent.read_text().replace("- [ ]", "- [x]"))
        self.assertIn("adr 0001 is proposed", self.check().stderr)
        self.write("docs/adr/0001-export.md", "---\nstatus: accepted\n---\n")
        self.assertEqual(self.check().returncode, 0, self.check().stderr)

    def test_a_change_after_the_proof_makes_it_stale(self) -> None:
        folder = self.new()
        self.write(f"{folder}/plan.md", "# Plan\n")
        self.write("export.txt", "x\n")
        self.write(f"{folder}/test.md", "# Test\n")
        for key, value in (("status", "Testing"), ("audit", "no"), ("adr", "none, because small")):
            self.set_field(folder, key, value)
        self.commit("build")
        self.assertEqual(self.run_module("proof", "drop-001").returncode, 0)
        self.set_field(folder, "status", "Tested")
        self.write("export.txt", "changed\n")
        self.assertIn("stale proof", self.check().stderr)

    def test_the_proof_refuses_loose_files_and_reports_a_failure(self) -> None:
        folder = self.new()
        self.write(f"{folder}/test.md", "# Test\n")
        self.commit("drop")
        self.write("loose.txt", "x\n")
        self.assertEqual(self.run_module("proof", "drop-001").returncode, 2)
        (self.root / "loose.txt").unlink()
        self.assertIn("FAIL", self.run_module("proof", "drop-001").stdout)

    def test_numbers_continue_from_earlier_card_names(self) -> None:
        self.write("pipelines/flow/drops/index.md", "| card-014-old | x |\n")
        folder = self.run_module("drops", "new", "next-thing", "--type", "defect").stdout.strip()
        self.assertEqual(folder, "pipelines/flow/drops/drop-015-next-thing")
        self.assertIn("type: defect", (self.root / folder / "intent.md").read_text())
        self.assertIn("drop-015 ○ defect", self.run_module("drops").stdout)

    def test_the_hook_runs_the_check_and_the_gate(self) -> None:
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        self.assertEqual(self.run_module("hook", "status").returncode, 0)
        self.write("pipelines/flow/flow.json", '{"gate": "test ! -f block"}\n')
        self.write("block", "x\n")
        self.git("add", "block", "pipelines/flow/flow.json")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("commit", "-q", "-m", "blocked")
        (self.root / "block").unlink()
        self.git("rm", "-q", "--cached", "block")
        self.git("commit", "-q", "-m", "passes")

    def test_an_update_keeps_local_edits(self) -> None:
        self.assertEqual(self.install("--check").returncode, 0)
        self.write("pipelines/flow/CONTEXT.md", "edited\n")
        self.write("pipelines/flow/FLOW-RULES.md", "mine\n")
        self.assertEqual(self.install("--check").returncode, 1)
        self.assertEqual(self.install().returncode, 1)
        self.assertEqual(self.install("--force").returncode, 0)
        self.assertEqual((self.root / "pipelines/flow/FLOW-RULES.md").read_text(), "mine\n")


if __name__ == "__main__":
    unittest.main()
