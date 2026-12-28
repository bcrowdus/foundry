"""The version check in validate_repo.py, run on a throwaway repository with its own origin."""

from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "validate_repo.py"
SPEC = importlib.util.spec_from_file_location("validate_repo", SCRIPT)
validate_repo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validate_repo)

IS_ROOT = hasattr(os, "geteuid") and os.geteuid() == 0  # Windows has no `geteuid`


class PluginVersions(unittest.TestCase):
    """`alpha` is at 1.9.1 and `beta` at 2.0.0 on `main`. Each test starts on a new branch."""

    def setUp(self) -> None:
        # Run from a git hook, these tests would otherwise act on the repository being committed.
        outside = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        environment = mock.patch.dict(os.environ, outside, clear=True)
        environment.start()
        self.addCleanup(environment.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.origin = Path(self.tmp.name) / "origin"
        self.root = Path(self.tmp.name) / "work"
        self.clock = 1_700_000_000
        self.origin.mkdir()
        self.git("init", "-q", "-b", "main", at=self.origin)
        self.identify(self.origin)
        (self.origin / ".gitignore").write_text("__pycache__/\n")
        self.release("alpha", "1.9.1", at=self.origin)
        self.release("beta", "2.0.0", at=self.origin)
        self.commit(at=self.origin)
        self.git("clone", "-q", str(self.origin), str(self.root), at=self.origin)
        self.identify(self.root)
        self.git("switch", "-q", "-c", "topic")

    def git(self, *args: str, at: Path | None = None) -> None:
        # Each command is a minute after the last, because git orders commits by their time.
        self.clock += 60
        subprocess.run(["git", "-C", str(at or self.root), *args], capture_output=True, check=True,
                       env={**os.environ, "GIT_COMMITTER_DATE": f"{self.clock} +0000"})

    def identify(self, at: Path) -> None:
        self.git("config", "user.email", "t@example.com", at=at)
        self.git("config", "user.name", "t", at=at)

    def commit(self, at: Path | None = None) -> None:
        self.git("add", "-A", at=at)  # a throwaway repository: everything in it is this test's
        self.git("commit", "-q", "-m", "change", at=at)

    def write(self, name: str, text: str, at: Path | None = None) -> None:
        path = (at or self.root) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, "utf-8")

    def set_version(self, plugin: str, version: object, at: Path | None = None) -> None:
        self.write(f"plugins/{plugin}/.claude-plugin/plugin.json",
                   json.dumps({"name": plugin, "version": version}), at)

    def release(self, plugin: str, version: str, at: Path | None = None) -> None:
        """New content under a version."""
        self.set_version(plugin, version, at)
        self.write(f"plugins/{plugin}/RULES.md", f"{plugin} rules at {version}\n", at)

    def release_on_main(self, plugin: str, version: str) -> None:
        self.release(plugin, version, at=self.origin)
        self.commit(at=self.origin)
        self.git("fetch", "-q")

    def check(self, *plugins: str, ci: str = "") -> tuple[list[str], str]:
        """What the check reports as failures, and what it prints."""
        errors: list[str] = []
        printed = io.StringIO()
        with (mock.patch.multiple(validate_repo, ROOT=self.root, PLUGINS_DIR=self.root / "plugins",
                                  PLUGIN_NAMES=plugins or ("alpha", "beta"), errors=errors),
              mock.patch.dict(os.environ, {"CI": ci}), contextlib.redirect_stdout(printed)):
            validate_repo.check_plugin_versions()
        return errors, printed.getvalue()

    def test_the_script_runs_this_check(self) -> None:
        with (mock.patch.object(validate_repo, "check_plugin_versions") as check,
              mock.patch.object(validate_repo, "errors", []),
              contextlib.redirect_stdout(io.StringIO())):
            validate_repo.main()
        check.assert_called_once_with()

    def test_changed_without_new_version_fails(self) -> None:
        self.write("plugins/alpha/RULES.md", "new rules\n")
        self.commit()
        errors, printed = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("alpha", errors[0])
        head = subprocess.run(["git", "-C", str(self.origin), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=True).stdout
        self.assertIn(f"compared with origin/main at {head[:7]}", printed)

    def test_lower_version_fails(self) -> None:
        self.release("alpha", "1.8.7")
        self.commit()
        errors, _ = self.check()
        self.assertEqual(len(errors), 1, errors)
        for part in ("'alpha'", "1.8.7", "1.9.1", "plugins/alpha/.claude-plugin/plugin.json"):
            self.assertIn(part, errors[0])

    def test_higher_version_passes(self) -> None:
        for version in ("1.9.2", "1.9.19", "1.10.0", "2.0.0"):
            with self.subTest(version):
                self.release("alpha", version)
                self.assertEqual(self.check()[0], [])

    def test_malformed_version_fails(self) -> None:
        for version in ("1.9.1\u0662", "01.9.2", "1.09.2", "1.9.02", "1.9", "1.9.2.1", "v1.9.2",
                        "1.9.2-rc1", "", "1.9.2\n", "1x9x2", 2, None):
            with self.subTest(repr(version)):
                self.set_version("alpha", version)
                errors, _ = self.check()
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("plugins/alpha/.claude-plugin/plugin.json", errors[0])

    def test_very_long_version(self) -> None:
        """Python does not turn text of more than 4,300 digits into a number."""
        long = f"1.9.{'9' * 5000}"
        self.write("plugins/alpha/RULES.md", "new rules\n")
        self.set_version("alpha", long)
        self.assertEqual(self.check()[0], [])
        self.release_on_main("alpha", long)
        for version, failures in ((long, 1), ("1.9.2", 1), ("1.10.0", 0)):
            with self.subTest(version[:9]):
                self.set_version("alpha", version)
                self.assertEqual(len(self.check()[0]), failures)

    def test_unusable_file_on_disk_is_reported(self) -> None:
        path = self.root / "plugins/alpha/.claude-plugin/plugin.json"
        for content in (b"[]", b'{"version": "1.9.2", "name": "\xff"}',
                        b'{"version": ' + b"9" * 5000 + b"}"):
            with self.subTest(content[:30]):
                path.write_bytes(content)
                errors, _ = self.check()
                self.assertEqual(len(errors), 1, errors)
                self.assertIn("plugins/alpha/.claude-plugin/plugin.json", errors[0])

    def test_version_taken_on_main_fails(self) -> None:
        self.release("alpha", "1.9.2")
        self.write("plugins/alpha/topic.md", "only on this branch\n")
        self.commit()
        self.assertEqual(self.check()[0], [])
        self.release_on_main("alpha", "1.9.2")
        self.assertEqual(len(self.check()[0]), 1)
        self.git("merge", "-q", "origin/main")  # no conflict: both made the same edit
        self.assertEqual(len(self.check()[0]), 1)

    def test_branch_behind_main_passes(self) -> None:
        self.release_on_main("alpha", "1.9.2")
        self.assertEqual(self.check()[0], [])

    def test_merging_main_passes(self) -> None:
        self.release("beta", "2.0.1")
        self.commit()
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        self.assertEqual(self.check()[0], [])
        self.commit()
        self.assertEqual(self.check()[0], [])

    def test_merging_main_passes_with_a_tracked_file_git_ignores(self) -> None:
        self.write("plugins/alpha/__pycache__/kept.pyc", "kept\n", at=self.origin)
        self.git("add", "--force", "plugins/alpha/__pycache__/kept.pyc", at=self.origin)
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        self.assertEqual(self.check()[0], [])

    def test_merging_main_passes_where_git_does_not_track_the_executable_bit(self) -> None:
        self.write("plugins/alpha/run.sh", "echo\n", at=self.origin)
        (self.origin / "plugins/alpha/run.sh").chmod(0o755)
        self.release_on_main("alpha", "1.9.2")
        self.git("config", "core.fileMode", "false")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        self.assertEqual(self.check()[0], [])

    def test_merging_main_passes_when_main_has_moved_again(self) -> None:
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        self.release_on_main("alpha", "1.9.3")
        self.assertEqual(self.check()[0], [])
        self.commit()
        self.assertEqual(self.check()[0], [])

    def test_merge_that_undoes_main_fails(self) -> None:
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        self.write("plugins/alpha/RULES.md", "alpha rules at 1.9.1\n")
        self.assertEqual(len(self.check()[0]), 1)
        self.commit()
        self.assertEqual(len(self.check()[0]), 1)

    def test_uncommitted_change_is_seen(self) -> None:
        self.write("plugins/alpha/RULES.md", "edited, not staged\n")
        self.assertEqual(len(self.check()[0]), 1)
        self.git("add", "plugins/alpha/RULES.md")
        self.assertEqual(len(self.check()[0]), 1)
        self.write("plugins/beta/new.md", "new, not staged\n")
        self.assertEqual(len(self.check()[0]), 2)

    def test_new_file_that_is_already_on_main_is_not_a_change(self) -> None:
        self.write("plugins/alpha/extra.md", "same text\n", at=self.origin)
        self.release_on_main("alpha", "1.9.2")
        self.write("plugins/alpha/extra.md", "same text\n")
        self.assertEqual(self.check()[0], [])
        self.write("plugins/alpha/extra.md", "other text\n")
        self.assertEqual(len(self.check()[0]), 1)

    def test_new_link_that_is_already_on_main_is_not_a_change(self) -> None:
        (self.origin / "plugins/alpha/link.md").symlink_to("RULES.md")
        self.release_on_main("alpha", "1.9.2")
        (self.root / "plugins/alpha/link.md").symlink_to("RULES.md")
        self.assertEqual(self.check()[0], [])

    def test_executable_bit_is_a_change(self) -> None:
        self.write("plugins/alpha/run.py", "same text\n", at=self.origin)
        self.release_on_main("alpha", "1.9.2")
        self.write("plugins/alpha/run.py", "same text\n")
        (self.root / "plugins/alpha/run.py").chmod(0o755)
        self.assertEqual(len(self.check()[0]), 1)

    def test_renamed_or_deleted_file_is_a_change(self) -> None:
        rules = self.root / "plugins/alpha/RULES.md"
        rules.rename(rules.with_name("RENAMED.md"))
        self.assertEqual(len(self.check()[0]), 1)
        rules.with_name("RENAMED.md").unlink()
        self.assertEqual(len(self.check()[0]), 1)
        self.commit()
        self.assertEqual(len(self.check()[0]), 1)

    def test_file_moved_to_another_plugin_changes_both(self) -> None:
        rules = self.root / "plugins/alpha/RULES.md"
        rules.rename(self.root / "plugins/beta/MOVED.md")
        self.set_version("beta", "2.0.1")
        errors, _ = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'alpha'", errors[0])

    def test_in_a_linked_worktree(self) -> None:
        worktree = Path(self.tmp.name) / "linked"
        self.git("worktree", "add", "-q", "-b", "linked", str(worktree))
        self.root = worktree
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        self.release_on_main("alpha", "1.9.3")
        self.assertEqual(self.check()[0], [])
        self.write("plugins/beta/RULES.md", "new rules\n")
        self.assertEqual(len(self.check()[0]), 1)

    def test_removed_from_git_but_kept_on_disk(self) -> None:
        self.git("rm", "-q", "--cached", "plugins/alpha/RULES.md")
        self.assertEqual(len(self.check()[0]), 1)
        self.git("commit", "-q", "-m", "change")
        self.assertEqual(len(self.check()[0]), 1)

    def test_staged_change_put_back_on_disk(self) -> None:
        before = (self.root / "plugins/alpha/RULES.md").read_text()
        self.write("plugins/alpha/RULES.md", "new rules\n")
        self.git("add", "plugins/alpha/RULES.md")
        self.write("plugins/alpha/RULES.md", before)
        self.assertEqual(len(self.check()[0]), 1)

    def test_merging_several_branches_passes(self) -> None:
        self.git("switch", "-q", "-c", "other")
        self.write("other.md", "other\n")
        self.commit()
        self.git("switch", "-q", "topic")
        self.write("topic.md", "topic\n")
        self.commit()
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "other", "origin/main")
        self.release_on_main("alpha", "1.9.3")
        self.assertEqual(self.check()[0], [])
        self.commit()
        self.assertEqual(self.check()[0], [])

    def test_squash_of_main_passes(self) -> None:
        self.write("topic.md", "topic\n")
        self.commit()
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--squash", "origin/main")
        self.assertEqual(self.check()[0], [])
        self.commit()
        self.assertEqual(self.check()[0], [])

    def test_main_and_branch_merged_into_each_other(self) -> None:
        self.release_on_main("alpha", "1.9.2")
        self.release("beta", "2.0.1")
        self.commit()  # the later one, so git names it first: the check has to ask for both
        self.git("fetch", "-q", str(self.root), "topic:topic", at=self.origin)
        self.git("merge", "-q", "origin/main")
        self.git("merge", "-q", "--no-ff", "topic", at=self.origin)
        self.release_on_main("alpha", "1.9.3")
        self.assertEqual(self.check()[0], [])
        self.write("plugins/beta/RULES.md", "changed again\n")
        self.assertEqual(len(self.check()[0]), 1)

    def test_open_merge_keeps_own_change(self) -> None:
        self.write("plugins/beta/RULES.md", "changed on this branch\n")
        self.commit()
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "--no-commit", "--no-ff", "origin/main")
        errors, _ = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("'beta'", errors[0])

    def test_open_merge_of_an_older_branch_passes(self) -> None:
        self.git("switch", "-q", "-c", "older")
        self.write("older.md", "older\n")
        self.commit()
        self.git("switch", "-q", "topic")
        self.release_on_main("alpha", "1.9.2")
        self.git("merge", "-q", "origin/main")
        self.release_on_main("alpha", "1.9.3")
        self.git("merge", "-q", "--no-commit", "--no-ff", "older")
        self.assertEqual(self.check()[0], [])

    def test_file_in_conflict_is_a_change(self) -> None:
        self.write("plugins/alpha/RULES.md", "changed on this branch\n")
        self.write("notes.md", "topic\n")
        self.commit()
        self.write("notes.md", "main\n", at=self.origin)
        self.release_on_main("alpha", "1.9.2")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "-q", "origin/main")
        self.assertEqual(len(self.check()[0]), 1)
        self.set_version("alpha", "1.9.3")
        self.assertEqual(self.check()[0], [])

    def test_a_folder_name_with_a_colon(self) -> None:
        self.root = self.root.rename(self.root.with_name("wo:rk"))
        self.assertEqual(self.check()[0], [])
        self.write("plugins/alpha/RULES.md", "new rules\n")
        self.assertEqual(len(self.check()[0]), 1)

    def test_nothing_is_written_in_git(self) -> None:
        self.write("plugins/alpha/RULES.md", "text git has not seen\n")

        def inside_git() -> dict[Path, bytes]:
            return {path: path.read_bytes() for path in (self.root / ".git").rglob("*") if path.is_file()}

        # A split index keeps a second file in `.git`: not set, set but not yet split, and split.
        for command in (["status"], ["config", "core.splitIndex", "true"],
                        ["update-index", "--split-index"]):
            with self.subTest(command):
                self.git(*command)
                before = inside_git()
                self.assertEqual(len(self.check()[0]), 1)
                self.assertEqual(inside_git(), before)

    def test_edit_that_only_the_content_shows(self) -> None:
        """Git trusts a file's size and time, unless the index is as old as the file."""
        self.git("config", "core.trustctime", "false")
        self.git("config", "core.checkStat", "minimal")
        rules, index = self.root / "plugins/alpha/RULES.md", self.root / ".git/index"
        old = (1_000_000_000, 1_000_000_000)
        os.utime(rules, old)
        self.git("add", "plugins/alpha/RULES.md")
        os.utime(index, old)
        self.write("plugins/alpha/RULES.md", rules.read_text().replace("1.9.1", "1.9.7"))
        os.utime(rules, old)
        self.assertEqual(len(self.check()[0]), 1)

    def test_file_name_outside_ascii(self) -> None:
        self.write("plugins/alpha/\u00e9.md", "new\n")
        errors, printed = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("not higher", errors[0])
        self.assertIn("compared with", printed)

    def test_file_git_was_told_not_to_look_at(self) -> None:
        for name, option in (("RULES.md", "--assume-unchanged"),
                             (".claude-plugin/plugin.json", "--skip-worktree")):
            with self.subTest(option):
                path = f"plugins/alpha/{name}"
                self.git("update-index", option, path)
                self.write(path, (self.root / path).read_text() + "\n")
                self.assertEqual(self.check()[0], [])

    def test_submodule_that_git_is_told_to_ignore_is_a_change(self) -> None:
        nested = self.root / "plugins/alpha/nested"
        nested.mkdir()
        self.git("init", "-q", at=nested)
        self.identify(nested)
        self.git("commit", "-q", "--allow-empty", "-m", "first", at=nested)
        self.commit()
        self.git("config", "diff.ignoreSubmodules", "all")
        self.assertEqual(len(self.check()[0]), 1)

    def test_ignored_file_is_not_a_change(self) -> None:
        self.write("plugins/alpha/__pycache__/a.pyc", "")
        self.assertEqual(self.check()[0], [])

    def test_new_and_removed_plugins(self) -> None:
        self.release("gamma", "0.1.0")
        self.assertEqual(self.check("alpha", "beta", "gamma")[0], [])

        self.write("plugins/alpha/__pycache__/a.pyc", "")
        for name in ("RULES.md", ".claude-plugin/plugin.json"):
            (self.root / "plugins/alpha" / name).unlink()
        self.assertEqual(self.check()[0], [])
        self.commit()
        self.assertEqual(self.check()[0], [])

        (self.root / "plugins/beta/.claude-plugin/plugin.json").unlink()
        self.write("plugins/delta/RULES.md", "a new plugin, not staged\n")
        for name in ("beta", "delta"):
            with self.subTest(name):
                errors, _ = self.check(name)
                self.assertEqual(len(errors), 1, errors)
                self.assertIn(f"plugins/{name}/.claude-plugin/plugin.json: missing", errors[0])

    def test_name_that_starts_with_another_plugins_name(self) -> None:
        self.release("alpha-two", "0.1.0")
        self.assertEqual(self.check("alpha", "alpha-two")[0], [])

    def test_unusable_version_on_main_passes(self) -> None:
        self.release_on_main("alpha", "1.9")
        self.release("alpha", "1.9.2")
        self.assertEqual(self.check()[0], [])
        for content in ("not JSON", "[]", f'{{"version": {"9" * 5000}}}'):
            with self.subTest(content[:30]):
                self.write("plugins/alpha/.claude-plugin/plugin.json", content, at=self.origin)
                self.commit(at=self.origin)
                self.git("fetch", "-q")
                self.assertEqual(self.check()[0], [])

    def cannot_read_main(self) -> None:
        self.set_version("beta", "2.0.0")
        self.write("plugins/alpha/RULES.md", "new rules\n")
        errors, printed = self.check(ci="true")
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("origin/main", errors[0])
        self.assertNotIn("compared with", printed)
        errors, printed = self.check()
        self.assertEqual(errors, [])
        self.assertIn("note: plugin versions were not compared", printed)
        self.set_version("beta", "1.9")  # the form of every version is still checked
        self.assertEqual(len(self.check()[0]), 1)

    def test_a_git_failure_is_reported_and_does_not_stop_the_script(self) -> None:
        nested = self.root / "plugins/alpha/nested"
        nested.mkdir()
        self.git("init", "-q", at=nested)  # `git add` refuses a repository with no commit
        errors, printed = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("nested", errors[0])
        self.assertNotIn("compared with", printed)

    def could_not_compare(self) -> str:
        """The one failure the check reports, where it does not say that it compared anything."""
        errors, printed = self.check()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("could not compare", errors[0])
        self.assertNotIn("compared with", printed)
        return errors[0]

    def test_index_cannot_be_read(self) -> None:
        index = self.root / ".git/index"
        content = index.read_bytes()
        index.unlink()
        with self.subTest("missing"):
            self.assertIn("No such file", self.could_not_compare())
        index.write_bytes(b"not an index")
        with self.subTest("damaged"):
            self.assertIn("index file", self.could_not_compare())
        index.write_bytes(content)
        index.chmod(0)
        with self.subTest("closed to the reader"):
            if IS_ROOT:
                self.skipTest("root can open every file")
            self.assertIn("Permission denied", self.could_not_compare())

    @unittest.skipIf(IS_ROOT, "root can open every file")
    def test_folder_that_cannot_be_opened(self) -> None:
        """Git only warns about one, and goes on as if nothing in it had changed."""
        self.write("plugins/alpha/docs/a.txt", "on main\n", at=self.origin)
        self.commit(at=self.origin)
        self.git("pull", "-q", "origin", "main")
        self.release("alpha", "1.9.2")
        self.git("config", "core.autocrlf", "input")
        (self.root / "plugins/alpha/a.txt").write_bytes(b"git warns about this line ending\r\n")
        self.write("plugins/alpha/docs/a.txt", "edited\n")
        self.write("plugins/alpha/new/a.txt", "new\n")
        self.write("plugins/alpha/__pycache__/a.pyc", "")
        # 0o444 shows the names in a folder and does not let anyone open what is in it.
        for name, mode in (("docs", 0), ("docs", 0o444), ("new", 0), ("__pycache__", 0)):
            with self.subTest(name, mode=oct(mode)):
                folder = self.root / "plugins/alpha" / name
                self.addCleanup(folder.chmod, 0o755)
                folder.chmod(mode)
                if name == "__pycache__":  # git ignores it
                    self.assertEqual(self.check()[0], [])
                else:
                    reason = self.could_not_compare()
                    self.assertIn(f"plugins/alpha/{name}/", reason)
                    self.assertNotIn("CRLF", reason)
                folder.chmod(0o755)

    @unittest.skipIf(IS_ROOT, "root can open every file")
    def test_version_file_that_cannot_be_opened(self) -> None:
        self.set_version("beta", "1.9")
        for name in ("plugin.json", ""):
            with self.subTest(name or "its folder"):
                path = self.root / "plugins/alpha/.claude-plugin" / name
                path.chmod(0)
                self.addCleanup(path.chmod, 0o755)
                errors, printed = self.check()
                self.assertTrue(any("plugins/alpha/.claude-plugin" in error for error in errors), errors)
                self.assertTrue(any("plugins/beta/" in error for error in errors), errors)
                self.assertNotIn("compared with", printed)

    @unittest.skipIf(IS_ROOT, "root can open every file")
    def test_reason_is_the_error_and_not_a_warning(self) -> None:
        self.git("config", "core.autocrlf", "input")
        (self.root / "plugins/alpha/a.txt").write_bytes(b"git warns about this line ending\r\n")
        self.write("plugins/alpha/\u00e9.txt", "closed\n")
        (self.root / "plugins/alpha/\u00e9.txt").chmod(0)
        reason = self.could_not_compare()
        self.assertIn("\u00e9.txt", reason)
        self.assertNotIn("warning", reason)

    def test_which_lines_are_the_reason(self) -> None:
        folder = Path(self.tmp.name) / "bin"
        folder.mkdir()
        for output, reason in (("warning: w\nerror: e\nfatal: f\n", "error: e; fatal: f"),
                               ("one\ntwo\n", "one; two"), ("", "no message"),
                               ("fatal: \\377\n", "fatal: ?")):  # the byte 0xff is not UTF-8
            with self.subTest(output):
                (folder / "git").write_text(f"#!/bin/sh\nprintf '{output}' >&2\nexit 1\n")
                (folder / "git").chmod(0o755)
                with mock.patch.dict(os.environ, {"PATH": f"{folder}{os.pathsep}{os.environ['PATH']}"}):
                    self.assertIn(f"({reason})", self.check(ci="true")[0][0])
        with self.subTest("git is asked for English, which is what the script looks for"):
            (folder / "git").write_text('#!/bin/sh\necho "fatal: $LC_ALL" >&2\nexit 1\n')
            path = f"{folder}{os.pathsep}{os.environ['PATH']}"
            with mock.patch.dict(os.environ, {"PATH": path, "LC_ALL": "de_DE.UTF-8"}):
                self.assertIn("(fatal: C)", self.check(ci="true")[0][0])

    def test_bad_version_is_reported_with_a_git_failure(self) -> None:
        self.set_version("beta", "1.9")
        for break_git in (lambda: (self.root / ".git/index").write_bytes(b"not an index"),
                          lambda: self.git("update-ref", "-d", "refs/remotes/origin/main")):
            break_git()
            errors, printed = self.check(ci="true")
            self.assertEqual(len(errors), 2, errors)
            self.assertIn("plugins/beta/.claude-plugin/plugin.json", errors[0])
            self.assertIn("origin/main", errors[1])
            self.assertNotIn("compared with", printed)

    def test_reason_with_a_byte_that_is_not_text(self) -> None:
        """`MERGE_HEAD` is where a test can put one: not every system allows it in a file name."""
        for content in (b"\xff\n", b"\0" * 41):  # zeros are what a power cut can leave
            with self.subTest(content[:2]):
                (self.root / ".git/MERGE_HEAD").write_bytes(content)
                errors, _ = self.check(ci="true")
                self.assertEqual(len(errors), 1, errors)
                errors[0].encode("utf-8")  # what printing it does; raises where it cannot be printed
                self.assertIn("note: plugin versions were not compared", self.check()[1])

    def test_what_counts_as_ci(self) -> None:
        self.git("update-ref", "-d", "refs/remotes/origin/main")
        for value, failures in (("true", 1), ("1", 1), ("woodpecker", 1),
                                ("", 0), ("false", 0), ("False", 0)):
            with self.subTest(value):
                self.assertEqual(len(self.check(ci=value)[0]), failures)

    def test_git_is_not_installed(self) -> None:
        with mock.patch.dict(os.environ, {"PATH": self.tmp.name}):
            self.cannot_read_main()

    def test_main_cannot_be_read(self) -> None:
        with self.subTest("no origin/main"):
            self.git("update-ref", "-d", "refs/remotes/origin/main")
            self.cannot_read_main()
        self.git("fetch", "-q")
        with self.subTest("no commit in common, as in a shallow checkout"):
            self.commit()
            self.git("switch", "-q", "--orphan", "other")
            self.release("alpha", "1.9.1")
            self.release("beta", "2.0.0")
            self.commit()
            self.cannot_read_main()
        with self.subTest("not a git repository"):
            self.release("alpha", "1.9.1")
            shutil.rmtree(self.root / ".git")
            self.cannot_read_main()


if __name__ == "__main__":
    unittest.main()
