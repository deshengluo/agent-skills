"""Regression tests for the actual snapshot shell recipe."""

import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SNAPSHOT = Path(__file__).resolve().parents[1] / "heterogeneous-blind-review/snapshot.md"
RECIPE = SNAPSHOT.read_text(encoding="utf-8").split("```sh\n", 1)[1].split("\n```", 1)[0]


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="blind-review-test-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root / "source"
        self.repo.mkdir()
        self.env = os.environ.copy()
        # Keep tests independent from the invoking user's Git configuration.
        for key in tuple(self.env):
            if key.startswith("GIT_"):
                del self.env[key]
        self.env.update(
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_CONFIG_NOSYSTEM="1",
            GIT_OPTIONAL_LOCKS="0",
            TMPDIR=str(self.root),
        )
        self.git("init", "-q")
        self.git("config", "user.name", "Snapshot test")
        self.git("config", "user.email", "snapshot@example.invalid")

    def git(self, *args, cwd=None):
        return subprocess.run(
            ["git", *args], cwd=cwd or self.repo, env=self.env,
            check=True, text=True, capture_output=True,
        ).stdout.strip()

    def write(self, name, content="data"):
        (self.repo / name).write_text(content, encoding="utf-8")

    def base(self, *files):
        for name in files:
            self.write(name, "baseline")
            self.git("add", "--", name)
        self.git("commit", "--allow-empty", "-qm", "base")
        return self.git("rev-parse", "HEAD")

    def run_snapshot(self, base, target, include_local, *paths, expect_error=False):
        env = self.env | {"base": base, "target": target, "include_local": include_local}
        status_before = self.git("status", "--short")
        index_before = (self.repo / ".git/index").read_bytes()
        result = subprocess.run(
            ["sh", "-c", RECIPE + '\n' + 'printf "%s\\n" "$review_dir"', "snapshot", *paths],
            cwd=self.repo, env=env, text=True, capture_output=True,
        )
        self.assertEqual(index_before, (self.repo / ".git/index").read_bytes())
        self.assertEqual(status_before, self.git("status", "--short"))
        if expect_error:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        directory = Path(result.stdout.splitlines()[-1])
        tree = (directory / "tree").read_text().strip()
        names = set(self.git("ls-tree", "-r", "--name-only", tree).splitlines())
        self.assertEqual(self.git("diff", "--name-only", tree, cwd=directory / "code"), "")
        self.assertEqual(self.git("diff", "--cached", "--name-only", tree, cwd=directory / "code"), "")
        return names, directory / "code"

    def test_empty_head_includes_only_named_file(self):
        base = self.base()
        self.write("present.txt")
        self.write("not-selected.txt")
        names, _ = self.run_snapshot(base, "HEAD", "yes", "present.txt")
        self.assertEqual(names, {"present.txt"})

    def test_ad_is_excluded_from_final_tree_but_kept_in_staged_tree(self):
        base = self.base("base.txt", "removed.txt")
        self.write("gone.txt", "staged")
        self.git("add", "--", "gone.txt")
        (self.repo / "gone.txt").unlink()
        self.write("present.txt")
        self.git("add", "--", "present.txt")
        self.write("base.txt", "working")
        (self.repo / "removed.txt").unlink()
        self.assertIn("AD gone.txt", self.git("status", "--short"))
        staged = self.git("write-tree")

        names, code = self.run_snapshot(base, "HEAD", "yes", "gone.txt", "present.txt")
        self.assertEqual(names, {"base.txt", "present.txt"})
        self.assertEqual((code / "base.txt").read_text(), "working")
        names, code = self.run_snapshot(base, staged, "no")
        self.assertEqual(names, {"base.txt", "removed.txt", "gone.txt", "present.txt"})
        self.assertEqual((code / "gone.txt").read_text(), "staged")
        self.assertEqual((code / "base.txt").read_text(), "baseline")

    def test_unexpected_missing_path_fails(self):
        base = self.base("base.txt")
        error = self.run_snapshot(base, "HEAD", "yes", "typo.txt", expect_error=True)
        self.assertIn("typo.txt", error)

    def test_deleted_rename_target_is_excluded(self):
        base = self.base("old.txt")
        self.git("mv", "old.txt", "new.txt")
        (self.repo / "new.txt").unlink()
        names, _ = self.run_snapshot(base, "HEAD", "yes", "new.txt")
        self.assertEqual(names, set())

    def test_dangling_symlink_is_included(self):
        base = self.base("base.txt")
        try:
            (self.repo / "link").symlink_to("no-such-target")
        except OSError as exc:
            self.skipTest(str(exc))
        names, code = self.run_snapshot(base, "HEAD", "yes", "link")
        self.assertEqual(names, {"base.txt", "link"})
        self.assertEqual(os.readlink(code / "link"), "no-such-target")

    def test_directory_is_rejected(self):
        base = self.base("base.txt")
        (self.repo / "dir").mkdir()
        self.write("dir/hidden.txt")
        error = self.run_snapshot(base, "HEAD", "yes", "dir", expect_error=True)
        self.assertIn("dir", error)


if __name__ == "__main__":
    unittest.main()
