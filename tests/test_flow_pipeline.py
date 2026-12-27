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


class Project(unittest.TestCase):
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


class Pipeline(Project):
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
        self.assertEqual(self.asked()[:5], [
            "mattpocock-skills:grill-me", "mattpocock-skills:diagnosing-bugs",
            "foundry-brain:digest-brain", "mattpocock-skills:retro", "code-review"])
        self.assertEqual(len(self.asked()), 14)
        self.assertIn("docs-only paths", self.asked())
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual(len(self.asked()), 14)  # the script leaves the project's file alone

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

    def test_the_plan_offers_the_new_review_row_over_the_old_one(self) -> None:
        offer = "offer the new row for code-review"
        self.assertNotIn(offer, self.install("--plan").stdout)
        for use in ("yes", "no"):
            old = (f"| `code-review` at `medium` | Claude Code | {use} | "
                   "Every change. Always name `medium`. |")
            self.write("pipelines/flow/FLOW-RULES.md", old + "\n")
            self.assertIn(offer, self.install("--plan").stdout)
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

class Gate(Project):
    """The hook's gate: unstaged files, and not running it again. `ran` counts the gate's runs."""

    def setUp(self) -> None:
        super().setUp()
        self.log = Path(self.tmp.name + ".log")
        self.addCleanup(self.log.unlink, missing_ok=True)
        self.write("code.txt", "good\n")
        # The gate fails when code.txt does not say good, and notes each run outside the tree.
        self.settings(gate=f"echo run >> {self.log}; grep -q good code.txt")
        self.commit("gate")

    def settings(self, **values: object) -> None:
        path = self.root / "pipelines/flow/flow.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), **values}))

    def hook(self, *args: str) -> subprocess.CompletedProcess[str]:
        return self.run_module("hook", *(args or ("run",)))

    def ran(self) -> int:
        return len(self.log.read_text().split()) if self.log.is_file() else 0

    def stage(self, name: str, text: str) -> None:
        self.write(name, text)
        self.git("add", name)

    def passes_once(self) -> None:
        """Stage a change and pass the gate on it."""
        self.stage("code.txt", "good 2\n")
        self.assertEqual(self.hook().returncode, 0)
        self.assertEqual(self.ran(), 1)

    def test_it_does_not_run_again_on_the_same_staged_tree(self) -> None:
        self.passes_once()
        done = self.hook()
        self.assertEqual((done.returncode, self.ran()), (0, 1))
        self.assertIn("not run again", done.stdout)
        self.assertEqual(self.hook("run", "--full").returncode, 0)
        self.assertEqual(self.ran(), 2)

    def test_a_changed_tree_runs_it_again(self) -> None:
        self.passes_once()
        self.stage("code.txt", "bad\n")
        self.assertEqual(self.hook().returncode, 1)
        self.stage("new.txt", "x\n")
        self.assertEqual(self.hook().returncode, 1)
        self.assertEqual(self.ran(), 3)

    def test_a_failure_is_not_remembered_as_a_pass(self) -> None:
        self.stage("code.txt", "bad\n")
        self.assertEqual(self.hook().returncode, 1)
        self.assertEqual(self.hook().returncode, 1)
        self.assertEqual(self.ran(), 2)

    def test_a_later_failure_forgets_the_pass(self) -> None:
        self.settings(gate=f"echo run >> {self.log}; test ! -e {self.log}.broken")
        self.commit("gate with an outside switch")
        broken = Path(f"{self.log}.broken")
        self.addCleanup(broken.unlink, missing_ok=True)
        self.passes_once()
        broken.write_text("")
        self.assertEqual(self.hook("run", "--full").returncode, 1)
        self.assertEqual(self.hook().returncode, 1)

    def test_another_gate_runs_it_again(self) -> None:
        self.passes_once()
        self.settings(gate="false")
        self.git("add", "pipelines/flow/flow.json")
        self.assertEqual(self.hook().returncode, 1)
        self.git("reset", "-q", "pipelines/flow/flow.json")
        self.git("checkout", "-q", "pipelines/flow/flow.json")
        self.git("update-index", "--assume-unchanged", "pipelines/flow/flow.json")
        self.settings(gate="false")
        done = self.hook()  # what is committed still holds the gate that passed
        self.assertEqual((done.returncode, self.ran()), (0, 1))

    def test_an_unstaged_settings_edit_cannot_turn_the_gate_off(self) -> None:
        self.stage("code.txt", "bad\n")
        self.settings(gate=None)
        done = self.hook()
        self.assertEqual(done.returncode, 1)
        self.assertIn("not staged: pipelines/flow/flow.json", done.stderr)

    def test_a_deleted_settings_file_cannot_turn_the_gate_off(self) -> None:
        self.stage("code.txt", "bad\n")
        (self.root / "pipelines/flow/flow.json").unlink()
        self.assertEqual(self.hook().returncode, 1)
        self.git("rm", "-q", "--cached", "pipelines/flow/flow.json")
        self.assertEqual(self.hook().returncode, 1)
        self.assertEqual(self.ran(), 1)  # refused first, then run and failed

    def test_a_commit_without_the_settings_file_is_warned_about(self) -> None:
        self.assertNotIn("is not in this commit", self.hook().stderr)
        self.git("rm", "-q", "pipelines/flow/flow.json")
        self.assertIn("is not in this commit", self.hook().stderr)

    def test_unstaged_or_new_files_are_refused(self) -> None:
        self.stage("code.txt", "bad\n")
        self.write("code.txt", "good\n")  # the fix is not staged
        done = self.hook()
        self.assertEqual((done.returncode, self.ran()), (1, 0))
        self.assertIn("not staged: code.txt", done.stderr)
        self.git("add", "code.txt")
        self.write("helper.txt", "x\n")
        self.assertIn("not staged: helper.txt", self.hook().stderr)
        self.assertEqual(self.ran(), 0)

    def test_commit_all_and_commit_paths_are_checked_as_committed(self) -> None:
        self.assertEqual(self.hook("install").returncode, 0)
        self.write("code.txt", "good 2\n")
        self.git("commit", "-q", "-am", "all")
        self.write("code.txt", "good 3\n")
        self.git("commit", "-q", "-m", "one path", "code.txt")
        self.write("code.txt", "bad\n")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("commit", "-q", "-am", "broken")
        self.assertEqual(self.ran(), 3)

    def test_the_drops_documents_may_stay_unstaged(self) -> None:
        folder = self.new()
        self.stage("code.txt", "good 2\n")
        self.assertEqual(self.hook().returncode, 0, self.hook().stderr)
        self.assertTrue(folder)

    def test_a_run_with_loose_documents_records_nothing(self) -> None:
        self.new()
        self.stage("code.txt", "good 2\n")
        self.hook()
        self.hook()
        self.assertEqual(self.ran(), 2)

    def test_a_hidden_edit_records_nothing(self) -> None:
        self.write("other.txt", "a\n")
        self.commit("other")
        self.git("update-index", "--assume-unchanged", "other.txt")
        self.write("other.txt", "edited where git does not look\n")
        self.stage("code.txt", "good 2\n")
        self.hook()
        self.hook()
        self.assertEqual(self.ran(), 2)

    def test_a_gate_that_changes_the_tree_records_nothing(self) -> None:
        self.settings(gate=f"echo run >> {self.log}; echo made > made.txt")
        self.commit("messy gate")
        self.stage("code.txt", "good 2\n")
        self.hook()
        (self.root / "made.txt").unlink()
        self.hook()
        self.assertEqual(self.ran(), 2)

    def test_a_gate_that_tidies_the_tree_records_nothing(self) -> None:
        loose = "pipelines/flow/drops/loose.txt"
        self.settings(gate=f"echo run >> {self.log}; rm -f {loose}")
        self.commit("tidying gate")
        self.write(loose, "there while the gate ran\n")
        self.stage("code.txt", "good 2\n")
        self.hook()
        self.hook()
        self.assertEqual(self.ran(), 2)

    def test_a_broken_record_runs_it(self) -> None:
        self.passes_once()
        (self.root / ".git" / "flow-gate-pass").write_text("nonsense\n")
        self.assertEqual(self.hook().returncode, 0)
        self.assertEqual(self.ran(), 2)

    def test_docs_only_on_top_of_a_pass_skips_it(self) -> None:
        self.settings(docs_only=["notes/", "README.md"])
        self.commit("docs paths")
        self.passes_once()
        self.git("commit", "-q", "-m", "code")
        for name in ("notes/a.md", "README.md"):
            self.stage(name, "words\n")
            done = self.hook()
            self.assertEqual((done.returncode, self.ran()), (0, 1), done.stderr)
            self.assertIn("only docs changed", done.stdout)
            self.git("commit", "-q", "-m", name)  # the next one builds on this docs commit
        self.stage("notes/b.md", "words\n")
        self.stage("code.txt", "bad\n")
        self.assertEqual(self.hook().returncode, 1)

    def test_docs_only_needs_a_passed_base(self) -> None:
        self.settings(docs_only=["notes/"])
        self.commit("docs paths, never passed")
        self.stage("notes/a.md", "words\n")
        self.hook()
        self.assertEqual(self.ran(), 1)

    def test_a_move_out_of_code_into_docs_runs_it(self) -> None:
        self.settings(docs_only=["notes/"])
        self.write("extra.txt", "x\n")
        self.commit("docs paths")
        self.passes_once()
        self.git("commit", "-q", "-m", "code")
        (self.root / "notes").mkdir()
        self.git("mv", "extra.txt", "notes/extra.txt")
        self.hook()
        self.assertEqual(self.ran(), 2)

    def test_the_pipeline_is_never_docs(self) -> None:
        self.settings(docs_only=["pipelines/", "."])
        self.commit("too broad")
        self.passes_once()
        self.git("commit", "-q", "-m", "code")
        self.stage("pipelines/flow/FLOW-RULES.md", "changed\n")
        self.hook()
        self.assertEqual(self.ran(), 2)

    def test_the_docs_gate_runs_in_its_place(self) -> None:
        self.settings(docs_only=["notes/"], docs_gate="! grep -r TODO notes")
        self.commit("docs gate")
        self.passes_once()
        self.git("commit", "-q", "-m", "code")
        self.stage("notes/a.md", "TODO\n")
        self.assertEqual(self.hook().returncode, 1)
        self.stage("notes/a.md", "done\n")
        self.assertEqual(self.hook().returncode, 0)
        self.assertEqual(self.ran(), 1)


class PickingUp(Project):
    def test_the_board_says_how_to_open_a_drop_on_another_branch(self) -> None:
        folder = self.new()
        self.git("switch", "-q", "-c", "feature/drop-001-add-export")
        self.commit("drop-001: intent")
        self.git("switch", "-q", "main")
        board = self.run_module("drops").stdout
        self.assertIn("git switch feature/drop-001-add-export", board)
        self.git("switch", "-q", "feature/drop-001-add-export")
        self.assertTrue((self.root / folder / "intent.md").is_file())

    def test_step_commits_are_found_by_their_messages(self) -> None:
        for message in ("drop-001 step 1: one", "drop-001 fix: a typo", "drop-001 step 2: two"):
            self.write("code.txt", message)
            self.git("add", "code.txt")
            done = self.run_module("hook", "commit", "-m", message)
            self.assertEqual(done.returncode, 0, done.stderr)
        found = self.git("log", "--format=%s", "--grep=^drop-001 ").stdout.splitlines()
        self.assertEqual([m for m in found if " step " in m],
                         ["drop-001 step 2: two", "drop-001 step 1: one"])

    def test_the_plan_offers_the_new_glossary_label_until_answered(self) -> None:
        offer = "offer the new label for the project glossary line"
        self.assertNotIn(offer, self.install("--plan").stdout)
        rules = "pipelines/flow/FLOW-RULES.md"
        self.write(rules, "- **Glossary:** GLOSSARY.md\n")
        self.assertIn(offer, self.install("--plan").stdout)
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual((self.root / rules).read_text(), "- **Glossary:** GLOSSARY.md\n")
        self.write(rules, "- **Glossary:** GLOSSARY.md Kept as it is.\n")
        self.assertNotIn(offer, self.install("--plan").stdout)


class PlainCopies(Project):
    def test_the_board_and_check_warn_until_each_is_written(self) -> None:
        folder = self.new()
        self.set_field(folder, "status", "Planned")
        self.write(f"{folder}/plan.md", "# Plan\n")
        done = self.check()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("no intent-plain.md", done.stderr)
        self.assertIn("no plan-plain.md", done.stderr)
        self.assertNotIn("spec-plain", done.stderr)
        self.assertIn("no plain copy of intent.md, plan.md", self.run_module("drops").stdout)
        self.write(f"{folder}/intent-plain.md", "plain\n")
        self.write(f"{folder}/plan-plain.md", "plain\n")
        self.assertNotIn("plain", self.check().stderr)
        self.assertNotIn("plain", self.run_module("drops").stdout)

    def test_the_lookup_and_its_steps_are_in_the_project(self) -> None:
        self.assertTrue((self.root / "pipelines/flow/in-laymans-terms.md").is_file())
        done = subprocess.run(
            [sys.executable, "pipelines/flow/tools/glossary_terms.py", "--glossary",
             "pipelines/flow/GLOSSARY.md"], cwd=self.root, input="one Drop", text=True,
            capture_output=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Drop", done.stdout)


class PostOffice(Project):
    OFFICE = "pipelines/flow/post-office"

    def post(self, *args: str) -> subprocess.CompletedProcess[str]:
        return self.run_module("post", *args)

    def entry(self, name: str, problem: str = "Exports are slow.", kind: str = "idea",
              **parts: str) -> str:
        done = self.post("add", name, "--kind", kind)
        self.assertEqual(done.returncode, 0, done.stderr)
        path = done.stdout.strip()
        text = (self.root / path).read_text()
        head = text.split("## Problem")[0].replace("raised_by:", "raised_by: Sam")
        body = "".join(f"## {key.replace('_', ' ')}\n\n{value}\n\n" for key, value in parts.items())
        self.write(path, f"{head}## Problem\n\n{problem}\n\n{body}")
        return path

    def board(self) -> str:
        return self.run_module("drops").stdout

    def test_setup_puts_it_in_and_it_starts_empty(self) -> None:
        for name in ("CONTEXT.md", "references/idea.md", "references/bug.md"):
            self.assertTrue((self.root / self.OFFICE / name).is_file(), name)
        self.assertIn("empty", self.post().stdout)
        self.assertNotIn("Post office", self.board())

    def test_an_update_adds_it_and_leaves_entries_alone(self) -> None:
        record = self.root / "pipelines/flow/factory.json"
        known = json.loads(record.read_text())
        known["files"] = {n: d for n, d in known["files"].items() if "post-office" not in n}
        record.write_text(json.dumps(known))
        shutil.rmtree(self.root / self.OFFICE)
        self.assertIn(f"create {self.OFFICE}/CONTEXT.md", self.install("--plan").stdout)
        self.assertEqual(self.install().returncode, 0)
        path = self.entry("streams")
        before = (self.root / path).read_text()
        self.assertEqual(self.install().returncode, 0)
        self.assertEqual((self.root / path).read_text(), before)

    def test_the_board_lists_what_is_waiting_next_first(self) -> None:
        self.entry("alpha")
        later = self.entry("beta", kind="bug")
        path = self.root / later
        path.write_text(path.read_text().replace("priority: later", "priority: next"))
        board = self.board()
        self.assertIn("Post office: 2 waiting", board)
        self.assertLess(board.index("beta"), board.index("alpha"))

    def test_a_name_is_never_used_twice(self) -> None:
        self.entry("streams")
        self.assertTrue(self.entry("streams").endswith("streams-2.md"))
        self.assertEqual(self.post("decline", "streams", "No.").returncode, 0)
        self.commit("decided")
        self.assertTrue(self.entry("streams").endswith("streams-3.md"))

    def test_an_unfilled_entry_is_warned_about_and_stops_nothing(self) -> None:
        self.assertEqual(self.post("add", "empty").returncode, 0)
        done = self.check()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("post office empty: warning: nothing is written under `## Problem`",
                      done.stderr)
        self.git("add", "-A")
        self.assertEqual(self.run_module("hook", "commit", "-m", "empty").returncode, 0)

    def test_accepting_fills_the_intent_and_removes_the_entry(self) -> None:
        path = self.entry("slow-export", "Exports are slow.", "bug",
                          Why_it_matters="People give up.", Outcome="Exports are quick.",
                          Done_when="- `test -f quick.txt`\n- manual: someone tries it")
        self.commit("noted")
        done = self.run_module("drops", "new", "speed-up", "--from", "slow-export")
        self.assertEqual(done.returncode, 0, done.stderr)
        intent = (self.root / done.stdout.strip() / "intent.md").read_text()
        for wanted in ("type: defect", "# Slow export", "Exports are slow.",
                       "Why it matters: People give up.", "raised by Sam on ", "Exports are quick.",
                       "- [ ] `test -f quick.txt`\n- [ ] manual: someone tries it"):
            self.assertIn(wanted, intent)
        self.assertNotIn("{one result", intent)
        self.assertIn("{Files, folders", intent)  # nothing said, so the question stays
        self.assertFalse((self.root / path).exists())
        self.assertNotIn("slow-export", self.board())  # decided and not yet committed
        self.commit("drop-001: intent")
        self.assertNotIn("Post office", self.board())

    def accept(self, name: str, slug: str = "x") -> subprocess.CompletedProcess[str]:
        return self.run_module("drops", "new", slug, "--from", name)

    def test_declining_keeps_the_entry_and_its_reason(self) -> None:
        path = self.entry("streams")
        self.assertEqual(self.post("decline", "streams", "Not wanted yet.").returncode, 0)
        self.assertFalse((self.root / path).exists())
        kept = (self.root / self.OFFICE / "declined/streams.md").read_text()
        self.assertIn("Exports are slow.", kept)
        self.assertIn("Not wanted yet.", kept)
        self.assertNotIn("streams", self.board())
        self.assertIn("Declined: 1", self.post().stdout)
        refused = self.accept("streams")
        self.assertEqual(refused.returncode, 2)
        self.assertIn("declined", refused.stderr)
        self.assertNotIn("post office", self.check().stderr)

    def on_another_branch(self) -> str:
        self.git("switch", "-q", "-c", "drop-001-other")
        path = self.entry("streams")
        self.commit("post office: add streams")
        self.git("switch", "-q", "main")
        self.assertIn("streams: Streams ~ drop-001-other", self.board())
        return path

    def merge_other(self, path: str) -> None:
        self.git("merge", "-q", "--no-edit", "drop-001-other")
        self.assertTrue((self.root / path).is_file())  # git brings the file back
        self.assertNotIn("streams:", self.board())
        self.assertIn("if a merge brought this file back", self.check().stderr)
        self.assertIn("delete accepted/streams.md instead", self.check().stderr)
        self.assertIn("already been accepted", self.accept("streams", "again").stderr)
        self.git("branch", "-q", "-d", "drop-001-other")
        self.assertNotIn("streams:", self.board())

    def test_an_entry_accepted_from_another_branch_stays_accepted_after_the_merge(self) -> None:
        path = self.on_another_branch()
        self.assertEqual(self.accept("streams").returncode, 0)
        self.commit("accepted")
        self.merge_other(path)

    def test_an_entry_copied_over_and_accepted_stays_accepted_after_the_merge(self) -> None:
        path = self.on_another_branch()
        self.git("checkout", "drop-001-other", "--", path)
        self.commit("bring it here")
        self.assertEqual(self.accept("streams").returncode, 0)
        self.commit("accepted")
        self.merge_other(path)

    def test_an_entry_declined_from_another_branch_merges_cleanly(self) -> None:
        self.on_another_branch()
        self.assertEqual(self.post("decline", "streams", "No.").returncode, 0)
        self.commit("decline")
        self.git("merge", "-q", "--no-edit", "drop-001-other")
        self.assertNotIn("streams:", self.board())

    def test_a_decision_on_another_branch_holds(self) -> None:
        self.entry("streams")
        self.commit("add")
        self.git("switch", "-q", "-c", "other")
        self.post("decline", "streams", "No.")
        self.commit("decline")
        self.git("switch", "-q", "main")  # which still holds the entry
        self.assertNotIn("streams:", self.board())

    def test_a_reverted_acceptance_brings_the_entry_back(self) -> None:
        self.entry("streams")
        self.commit("add")
        self.assertEqual(self.accept("streams").returncode, 0)
        self.commit("accepted")
        self.git("revert", "--no-edit", "HEAD")
        self.assertIn("streams:", self.board())

    def test_accepting_keeps_text_under_any_heading(self) -> None:
        path = self.root / self.entry("notes", Notes="Ask Sam.", Problem="Said twice.")
        path.write_text(path.read_text().replace("## Problem", "Before the headings.\n\n## Problem", 1)
                        + '## Example\n\n{"a": 1}\n')
        done = self.accept("notes")
        self.assertEqual(done.returncode, 0, done.stderr)
        intent = (self.root / done.stdout.strip() / "intent.md").read_text()
        for wanted in ("Exports are slow.", "Said twice.", "Before the headings.", "### Notes",
                       "Ask Sam.", '{"a": 1}'):
            self.assertIn(wanted, intent)

    def test_an_entry_that_is_not_utf8_stops_nothing_else(self) -> None:
        self.git("switch", "-q", "-c", "other")
        (self.root / self.OFFICE / "latin.md").write_bytes(
            b"---\nkind: idea\npriority: later\n---\n# Caf\xe9\n\n## Problem\n\nx\n")
        self.commit("latin-1")
        self.git("switch", "-q", "main")
        self.assertIn("latin:", self.board())
        self.entry("streams")
        self.assertEqual(self.accept("streams").returncode, 0)
        refused = self.accept("latin", "y")
        self.assertIn("not saved as UTF-8", refused.stderr)
        self.git("switch", "-q", "other")
        self.assertIn("not saved as UTF-8", self.check().stderr)

    def test_an_entry_does_not_disturb_a_proof_or_the_gate(self) -> None:
        folder = self.ready_drop("export", 1)
        self.entry("later-thing")
        self.assertNotIn("stale", self.check().stderr)
        self.set_field(folder, "status", "Testing")
        self.commit_path(folder)
        self.assertEqual(self.run_module("proof", "drop-001").returncode, 0)

    def commit_path(self, path: str) -> None:
        self.git("add", path)
        self.git("commit", "-q", "-m", "path")

    ready_drop = Pipeline.ready_drop
    prove = Pipeline.prove

if __name__ == "__main__":
    unittest.main()
