"""The change pipeline, installed into a throwaway repository and driven end to end."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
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
        return subprocess.run([sys.executable, "-m", f"pipelines.flow.tools.{module}", *args],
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

    def ready_drop(self, slug: str, number: int) -> str:
        """A drop taken to Tested on its own branch, its code in `<slug>.txt`."""
        folder = self.run_module("drops", "new", slug).stdout.strip()
        self.git("switch", "-q", "-c", f"drop-{number:03d}-{slug}")
        self.assertEqual(folder, f"pipelines/flow/drops/drop-{number:03d}-{slug}")
        intent = self.root / folder / "intent.md"
        text = intent.read_text().split("## Done when")[0]
        intent.write_text(text + f"## Done when\n\n- [ ] exists: `test -f {slug}.txt`\n")
        self.write(f"{folder}/plan.md", "# Plan\n")
        self.write(f"{folder}/test.md", "# Test\n")
        for key, value in (("status", "Testing"), ("audit", "no"), ("adr", "none, because x")):
            self.set_field(folder, key, value)
        self.write(f"{slug}.txt", "x\n")
        self.commit(f"build {slug}")
        self.prove(folder, number)
        return folder

    def prove(self, folder: str, number: int) -> None:
        self.set_field(folder, "status", "Testing")
        if self.git("status", "--porcelain").stdout:
            self.commit("testing")
        proof = self.run_module("proof", f"drop-{number:03d}")
        self.assertEqual(proof.returncode, 0, proof.stdout + proof.stderr)
        self.set_field(folder, "status", "Tested")
        self.commit("tested")

    def test_a_commit_after_tested_makes_the_proof_stale(self) -> None:
        self.ready_drop("export", 1)
        self.assertEqual(self.check().returncode, 0, self.check().stderr)
        (self.root / "export.txt").unlink()
        self.commit("remove it")
        self.assertIn("stale proof", self.check().stderr)
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "drop-001-export")
        self.assertIn("stale proof", self.check().stderr)

    def merged_pair(self) -> tuple[str, str]:
        """Two tested drops brought to main as Deploy step 1 does it, before the proofs re-run."""
        first = self.ready_drop("first", 1)
        self.git("switch", "-q", "main")
        second = self.ready_drop("second", 2)
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "drop-001-first")
        self.git("switch", "-q", "drop-002-second")
        self.git("rebase", "-q", "main")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "drop-002-second")
        return first, second

    def reprove(self) -> None:
        for number in (1, 2):
            proof = self.run_module("proof", f"drop-{number:03d}")
            self.assertEqual(proof.returncode, 0, proof.stdout + proof.stderr)
        self.git("add", "pipelines/flow/drops")
        done = self.run_module("hook", "commit", "-m", "proofs")
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_deploy_batch_passes_once_the_proofs_run_again(self) -> None:
        self.git("init", "-q", "--bare", self.tmp.name + "-remote")
        self.addCleanup(shutil.rmtree, self.tmp.name + "-remote", True)
        self.git("remote", "add", "origin", self.tmp.name + "-remote")
        first = self.ready_drop("first", 1)
        self.git("push", "-q", "origin", "drop-001-first")
        self.git("switch", "-q", "main")
        self.ready_drop("second", 2)
        self.git("push", "-q", "origin", "drop-002-second")  # stays behind the rebase below
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "drop-001-first")
        self.git("switch", "-q", "drop-002-second")
        self.git("rebase", "-q", "main")
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "drop-002-second")
        self.git("branch", "-q", "-d", "drop-001-first", "drop-002-second")
        self.assertIn("stale proof", self.check().stderr)  # the first has not seen the second
        self.reprove()
        self.assertEqual(self.check().returncode, 0, self.check().stderr)
        self.assertTrue((self.root / first / "test.md").is_file())

    def test_a_change_on_main_during_a_batch_is_caught(self) -> None:
        self.merged_pair()
        self.reprove()
        (self.root / "first.txt").unlink()
        self.commit("delete it on main")
        self.assertIn("stale proof", self.check().stderr)
        self.assertNotEqual(self.run_module("proof", "drop-001").returncode, 0)

    def test_unrelated_commits_pass_while_a_tested_drop_is_on_main(self) -> None:
        folder = self.ready_drop("export", 1)
        self.git("switch", "-q", "main")
        self.git("merge", "-q", "drop-001-export")
        self.write("note.txt", "x\n")
        self.git("add", "note.txt")
        done = self.run_module("hook", "commit", "-m", "note")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("warning: stale proof", done.stderr)
        self.assertEqual(self.check().returncode, 1)  # the check stays strict
        with open(self.root / folder / "test.md", "a") as test:
            test.write("\n")
        self.git("add", folder)
        self.assertEqual(self.run_module("hook", "commit", "-m", "touches it").returncode, 1)
        self.set_field(folder, "status", "Done")
        intent = self.root / folder / "intent.md"
        intent.write_text(intent.read_text().replace("- [ ]", "- [x]"))
        self.assertNotIn("stale proof", self.check().stderr)

    def test_the_hook_refuses_the_commit_that_makes_a_proof_stale(self) -> None:
        self.ready_drop("export", 1)
        self.write("export.txt", "changed\n")
        self.git("add", "export.txt")
        done = self.run_module("hook", "commit", "-m", "late")
        self.assertEqual(done.returncode, 1)
        self.assertIn("stale proof", done.stderr)
        self.assertIn("status: Testing", done.stderr)

    def test_numbers_and_board_see_other_branches(self) -> None:
        self.ready_drop("first", 1)
        self.git("switch", "-q", "main")
        self.assertIn("drop-001 ● ~", self.run_module("drops").stdout)
        folder = self.run_module("drops", "new", "second").stdout.strip()
        self.assertEqual(folder, "pipelines/flow/drops/drop-002-second")

    def test_commit_checks_with_no_hook_or_another_hook(self) -> None:
        folder = self.new()
        self.git("add", folder)
        self.set_field(folder, "status", "Shipped")  # on disk only: not what is committed
        ok = self.run_module("hook", "commit", "-m", "intent")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.git("add", folder)
        refused = self.run_module("hook", "commit", "-m", "bad")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("Shipped", refused.stderr)
        self.write(".git/hooks/pre-commit", "#!/bin/sh\nexit 0\n")
        (self.root / ".git/hooks/pre-commit").chmod(0o755)
        self.assertEqual(self.run_module("hook", "commit", "-m", "bad").returncode, 1)

    def test_the_hook_checks_the_staged_files(self) -> None:
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        folder = self.new()
        self.set_field(folder, "status", "Shipped")
        self.git("add", folder)
        self.set_field(folder, "status", "Capturing")  # fixed on disk, not staged
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("commit", "-q", "-m", "bad")

    def test_force_keeps_the_old_hook(self) -> None:
        self.write(".git/hooks/pre-commit", "mine\n")
        self.assertEqual(self.run_module("hook", "install").returncode, 1)
        self.assertEqual(self.run_module("hook", "install", "--force").returncode, 0)
        self.assertEqual((self.root / ".git/hooks/pre-commit.bak").read_text(), "mine\n")

    def test_install_refuses_a_subfolder(self) -> None:
        (self.root / "sub").mkdir()
        done = subprocess.run([sys.executable, str(PLUGIN / "tools" / "install.py"),
                               str(self.root / "sub")], capture_output=True, text=True)
        self.assertEqual(done.returncode, 2)

    def test_the_gate_in_a_linked_worktree_sees_no_git_variables(self) -> None:
        self.write("pipelines/flow/flow.json", '{"gate": "test -z \\"$GIT_DIR\\""}\n')
        self.commit("gate")
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        other = Path(self.tmp.name + "-wt")
        self.git("worktree", "add", "-q", str(other), "-b", "side")
        self.addCleanup(shutil.rmtree, other, True)
        (other / "file").write_text("x\n")
        for args in (["add", "file"], ["commit", "-q", "-m", "in worktree"]):
            done = subprocess.run(["git", "-C", str(other), *args], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)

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

    def test_the_plan_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as fresh:
            done = subprocess.run([sys.executable, str(PLUGIN / "tools" / "install.py"), fresh,
                                   "--plan"], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("create pipelines/flow/CONTEXT.md", done.stdout)
            self.assertIn("create pipelines/flow/flow.json", done.stdout)
            self.assertEqual(os.listdir(fresh), [])
        plan = self.install("--plan").stdout.splitlines()
        self.assertEqual([x for x in plan if not x.startswith("ask about ")], [])
        self.write("pipelines/flow/CONTEXT.md", "edited\n")
        self.assertIn("overwrite your edit to pipelines/flow/CONTEXT.md",
                      self.install("--plan").stdout)
        self.assertEqual((self.root / "pipelines/flow/CONTEXT.md").read_text(), "edited\n")

    def test_no_glossary_is_a_valid_setting(self) -> None:
        self.write("pipelines/flow/flow.json", '{"glossary": null}\n')
        self.ready_drop("export", 1)
        self.assertEqual(self.check().returncode, 0, self.check().stderr)

    def test_an_installed_package_named_pipelines_does_not_take_over(self) -> None:
        with tempfile.TemporaryDirectory() as site:
            (Path(site) / "pipelines").mkdir()
            (Path(site) / "pipelines" / "__init__.py").write_text("")
            done = subprocess.run([sys.executable, "-m", "pipelines.flow.tools.drops"],
                                  cwd=self.root, capture_output=True, text=True,
                                  env={**os.environ, "PYTHONPATH": site})
            self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_projects_own_pipelines_files_are_left_alone(self) -> None:
        self.write("pipelines/__init__.py", "OWN = 1\n")
        self.write("pipelines/.gitignore", "data/\n")
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual((self.root / "pipelines/__init__.py").read_text(), "OWN = 1\n")
        self.assertEqual((self.root / "pipelines/.gitignore").read_text(), "data/\n")
        self.assertNotIn("pipelines/__init__.py",
                         (self.root / "pipelines/flow/factory.json").read_text())
        self.ready_drop("export", 1)  # the proof runs though the cache is not ignored

    def test_an_update_moves_the_scripts_out_of_the_root_folder(self) -> None:
        record = self.root / "pipelines/flow/factory.json"
        data = json.loads(record.read_text())
        self.write("flow_pipeline/hook.py", "old\n")
        self.write("flow_pipeline/__pycache__/hook.cpython-312.pyc", "cache")
        data["files"]["flow_pipeline/hook.py"] = hashlib.sha256(b"old\n").hexdigest()
        record.write_text(json.dumps(data))
        old = "#!/bin/sh\n# flow_pipeline.hook\nexec python3 -m flow_pipeline.hook run\n"
        self.write(".git/hooks/pre-commit", old)
        plan = self.install("--plan").stdout
        self.assertIn("remove flow_pipeline/hook.py", plan)
        self.assertIn("replace the commit hook", plan)
        done = self.install()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse((self.root / "flow_pipeline").exists())
        self.assertIn("pipelines.flow.tools.hook run",
                      (self.root / ".git/hooks/pre-commit").read_text())

    def test_the_hook_lets_a_branch_without_the_pipeline_commit(self) -> None:
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        self.git("switch", "-q", "--orphan", "older")
        self.write("note.txt", "x\n")
        self.git("add", "note.txt")
        done = self.git("commit", "-q", "-m", "before the pipeline")
        self.assertIn("merge the branch that has the pipeline", done.stderr)

    def test_a_hook_script_deleted_but_tracked_still_refuses(self) -> None:
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        (self.root / "pipelines/flow/tools/hook.py").unlink()
        self.write("note.txt", "x\n")
        self.git("add", "note.txt")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("commit", "-q", "-m", "unchecked")

    def test_an_update_keeps_a_copy_of_an_edited_hook(self) -> None:
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        hook = self.root / ".git/hooks/pre-commit"
        hook.write_text(hook.read_text() + "echo mine\n")
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        self.assertIn("echo mine", (self.root / ".git/hooks/pre-commit.bak").read_text())

    def test_the_plan_warns_of_a_package_it_would_hide(self) -> None:
        with tempfile.TemporaryDirectory() as site, tempfile.TemporaryDirectory() as fresh:
            (Path(site) / "pipelines").mkdir()
            (Path(site) / "pipelines" / "__init__.py").write_text("")
            done = subprocess.run([sys.executable, str(PLUGIN / "tools" / "install.py"), fresh,
                                   "--plan"], capture_output=True, text=True,
                                  env={**os.environ, "PYTHONPATH": site})
            self.assertIn("warning: an installed package named pipelines", done.stdout)

    def test_a_prefixed_branch_is_the_drops_own(self) -> None:
        self.ready_drop("export", 1)
        self.git("branch", "-q", "-m", "feature/drop-001-export")
        self.write("export.txt", "changed\n")
        self.git("add", "export.txt")
        done = self.run_module("hook", "commit", "-m", "late")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("status: Testing", done.stderr)

    def test_a_gate_reading_staged_files_sees_commit_all(self) -> None:
        self.write("bad.txt", "x\n")
        self.write("pipelines/flow/flow.json",
                   '{"gate": "! git diff --cached --name-only | grep -q bad.txt"}\n')
        self.commit("start")
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        self.write("bad.txt", "changed\n")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("commit", "-q", "-a", "-m", "all")

    def test_a_gate_making_repositories_cannot_reach_the_index_of_commit_all(self) -> None:
        self.write("kept.txt", "x\n")
        self.write("pipelines/flow/flow.json",
                   '{"gate": "d=$(mktemp -d) && git init -q $d && cd $d && touch stray && '
                   'git add stray; rm -rf $d"}\n')
        self.commit("start")
        self.assertEqual(self.run_module("hook", "install").returncode, 0)
        self.write("kept.txt", "changed\n")
        self.git("commit", "-q", "-a", "-m", "all")
        self.assertNotIn("stray", self.git("ls-tree", "-r", "--name-only", "HEAD").stdout)

    def test_setup_starts_the_done_log_once(self) -> None:
        log = self.root / "pipelines/flow/drops/index.md"
        self.assertIn("| Drop | Title |", log.read_text())
        log.write_text("mine\n")
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual(log.read_text(), "mine\n")

    def test_an_update_keeps_local_edits(self) -> None:
        self.assertEqual(self.install("--check").returncode, 0)
        self.write("pipelines/flow/CONTEXT.md", "edited\n")
        self.write("pipelines/flow/FLOW-RULES.md", "mine\n")
        self.assertEqual(self.install("--check").returncode, 1)
        self.assertEqual(self.install().returncode, 1)
        self.assertEqual(self.install("--force").returncode, 0)
        self.assertEqual((self.root / "pipelines/flow/FLOW-RULES.md").read_text(), "mine\n")

    def asked(self) -> list[str]:
        plan = self.install("--plan").stdout.splitlines()
        return [line.removeprefix("ask about ") for line in plan if line.startswith("ask about ")]

    def test_the_plan_asks_about_reviews_not_yet_chosen(self) -> None:
        unchosen = ["mattpocock-skills:code-review", "foundry-python:review-python",
                    "foundry-python:rubric-audit", "mattpocock-skills:prototype",
                    "mattpocock-skills:to-spec", "foundry-python:architect-feature",
                    "mattpocock-skills:domain-modeling", "foundry-python:promote-finding"]
        self.assertEqual(self.asked(), unchosen)
        rules = self.root / "pipelines/flow/FLOW-RULES.md"
        rules.write_text(rules.read_text().replace("{yes or no}", "no"))
        self.assertEqual(self.asked(), [])

    def test_the_plan_offers_every_review_to_a_project_set_up_without_them(self) -> None:
        self.write("pipelines/flow/FLOW-RULES.md",
                   "| Build | `mattpocock-skills:tdd` | Agent runs | Test-first steps. |\n")
        self.assertEqual(self.asked()[:3], ["mattpocock-skills:grill-me",
                                            "mattpocock-skills:diagnosing-bugs", "code-review"])
        self.assertEqual(len(self.asked()), 11)
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual(len(self.asked()), 11)  # the script leaves the project's file alone

    def test_the_plan_offers_the_new_diagnosing_row_over_the_old_one(self) -> None:
        offer = "offer the new row for mattpocock-skills:diagnosing-bugs"
        old = ("| Build | `mattpocock-skills:diagnosing-bugs` | Agent runs | "
               "`type: defect` drops. |")
        self.assertNotIn(offer, self.install("--plan").stdout)
        self.write("pipelines/flow/FLOW-RULES.md", old + "\n")
        self.assertIn(offer, self.install("--plan").stdout)
        self.assertNotIn("ask about mattpocock-skills:diagnosing-bugs",
                         self.install("--plan").stdout)
        self.write("pipelines/flow/FLOW-RULES.md", old[:-2] + " Kept as it is. |\n")
        self.assertNotIn(offer, self.install("--plan").stdout)

    def test_the_plan_offers_new_wording_over_the_old(self) -> None:
        offer = "offer the new wording above the skills table"
        self.assertNotIn(offer, self.install("--plan").stdout)
        for old in ("delete the row where it is absent.", "delete the row where\nit is absent."):
            self.write("pipelines/flow/FLOW-RULES.md", f"A plugin entry: {old}\n")
            self.assertIn(offer, self.install("--plan").stdout)
        self.write("pipelines/flow/FLOW-RULES.md",
                   "delete the row where\nit is absent. Kept as it is.\n")
        self.assertNotIn(offer, self.install("--plan").stdout)

    def test_the_done_log_shows_how_to_read_a_deleted_drop(self) -> None:
        log = (self.root / "pipelines/flow/drops/index.md").read_text()
        list_files, open_file = re.findall(r"`(git [^`]+)`", log)
        folder = self.new()
        self.commit("drop")
        last = self.git("log", "-1", "--format=%h", "--", folder).stdout.strip()
        wanted = (self.root / folder / "intent.md").read_text()
        shutil.rmtree(self.root / folder)
        self.commit("done")

        def run(command: str) -> str:
            args = command.replace("<last commit>", last).replace("<path>", f"{folder}/intent.md")
            return self.git(*args.split()[1:]).stdout

        self.assertIn(f"{folder}/intent.md", run(list_files).splitlines())
        self.assertEqual(run(open_file), wanted)


if __name__ == "__main__":
    unittest.main()
