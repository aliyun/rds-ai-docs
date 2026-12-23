"""在临时 Git 仓库验证安全边界，不触碰真实存档或远端。"""
import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("archive", Path(__file__).parents[1] / "scripts/archive.py")
archive = importlib.util.module_from_spec(spec)
spec.loader.exec_module(archive)


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = Path.cwd()
        os.chdir(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(os.chdir, self.old)
        self.git("init", "-q")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.com")
        Path("1.0.0").mkdir()
        Path("1.0.0/index.html").write_text("frozen")
        self.git("add", ".")
        self.git("commit", "-qm", "initial")
        self.git("branch", "gh-pages")
        self.tree = self.git("rev-parse", "gh-pages:1.0.0")

    def git(self, *args):
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()

    def test_version_validation(self):
        for v in ["1.0.0", "1.2.3-rc.1"]:
            self.assertEqual(archive.validate_version(v), v)
        for v in ["../foo", "-x", "", "1/2/3"]:
            with self.assertRaises(ValueError):
                archive.validate_version(v)

    def test_manifest_duplicates(self):
        p = Path("manifest.md")
        p.write_text(f"| 1.0.0 | date | `{self.tree}` | sha | tag |\n" * 2)
        with self.assertRaisesRegex(ValueError, "重复"):
            archive.manifest(p)

    def test_tree_immutability(self):
        archive.verify("gh-pages", {"1.0.0": self.tree})
        with self.assertRaisesRegex(ValueError, "被改动"):
            archive.verify("gh-pages", {"1.0.0": "0" * 40})

    def test_existing_directory_cannot_be_refrozen(self):
        with self.assertRaisesRegex(ValueError, "已存在"):
            archive.assert_new("1.0.0", "gh-pages", {}, None)

    def test_existing_tag_cannot_be_refrozen(self):
        self.git("tag", "docs-archive-v2.0.0")
        with self.assertRaisesRegex(ValueError, "已存在"):
            archive.assert_new("2.0.0", "gh-pages", {}, None)

    def test_network_error_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "无法查询"):
            archive.fetch("gh-pages", {})

    def test_missing_remote_requires_empty_manifest(self):
        bare = Path("remote.git")
        self.git("init", "--bare", "-q", str(bare))
        self.git("remote", "add", "origin", str(bare.resolve()))
        self.assertIsNone(archive.fetch("gh-pages", {}))
        with self.assertRaisesRegex(ValueError, "拒绝丢弃"):
            archive.fetch("gh-pages", {"1.0.0": self.tree})

    def test_fetch_checks_remote_tree(self):
        bare = Path("remote.git")
        self.git("init", "--bare", "-q", str(bare))
        self.git("remote", "add", "origin", str(bare.resolve()))
        self.git("push", "origin", "gh-pages")
        ref = archive.fetch("gh-pages", {"1.0.0": self.tree})
        self.assertEqual(ref, "refs/remotes/origin/gh-pages")
        with self.assertRaisesRegex(ValueError, "被改动"):
            archive.fetch("gh-pages", {"1.0.0": "0" * 40})


if __name__ == "__main__":
    unittest.main()
