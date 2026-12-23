import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import hide_versions
import verify


def make_site(tmp: str, rows: list[dict]) -> Path:
    root = Path(tmp)
    for row in rows:
        for name in [row["version"], *row.get("aliases", [])]:
            d = root / name
            d.mkdir(parents=True)
            (d / "index.html").write_text("<html></html>", encoding="utf-8")
            (d / "sitemap.xml").write_text("<urlset></urlset>", encoding="utf-8")
    (root / "index.html").write_text("<html>redirect</html>", encoding="utf-8")
    (root / "versions.json").write_text(json.dumps(rows), encoding="utf-8")
    return root


class HideVersionsTests(unittest.TestCase):
    ROWS = [
        {"version": "1.4.7", "title": "1.4.7", "aliases": []},
        {"version": "0.0.1", "title": "0.0.1", "aliases": ["latest"]},
    ]

    def test_hide_archived_version_keeps_latest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_site(tmp, self.ROWS)
            removed = hide_versions.hide(root, ["1.4.7"], "0.0.1")
            self.assertEqual(removed, ["1.4.7"])
            self.assertFalse((root / "1.4.7").exists())
            self.assertTrue((root / "latest" / "index.html").is_file())
            self.assertTrue((root / "0.0.1" / "index.html").is_file())
            self.assertEqual(verify.structure_errors(root), [])
            rows = json.loads((root / "versions.json").read_text(encoding="utf-8"))
            self.assertEqual([r["version"] for r in rows], ["0.0.1"])

    def test_refuses_current_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_site(tmp, self.ROWS)
            with self.assertRaisesRegex(ValueError, "当前工作版本"):
                hide_versions.hide(root, ["0.0.1"], "0.0.1")
            self.assertTrue((root / "0.0.1").is_dir())

    def test_refuses_latest_holder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_site(tmp, self.ROWS)
            with self.assertRaisesRegex(ValueError, "latest"):
                hide_versions.hide(root, ["0.0.1"], "9.9.9")
            with self.assertRaisesRegex(ValueError, "latest"):
                hide_versions.hide(root, ["latest"], "9.9.9")
            self.assertTrue((root / "latest").is_dir())

    def test_empty_list_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_site(tmp, self.ROWS)
            before = (root / "versions.json").read_text(encoding="utf-8")
            self.assertEqual(hide_versions.hide(root, [], "0.0.1"), [])
            self.assertEqual((root / "versions.json").read_text(encoding="utf-8"), before)

    def test_hide_alias_only(self):
        rows = [
            {"version": "2.0.0", "title": "2.0.0", "aliases": ["stable"]},
            {"version": "0.0.1", "title": "0.0.1", "aliases": ["latest"]},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = make_site(tmp, rows)
            removed = hide_versions.hide(root, ["stable"], "0.0.1")
            self.assertEqual(removed, ["stable"])
            self.assertFalse((root / "stable").exists())
            self.assertTrue((root / "2.0.0").is_dir())
            self.assertEqual(verify.structure_errors(root), [])
            kept = json.loads((root / "versions.json").read_text(encoding="utf-8"))
            self.assertEqual(kept[0]["aliases"], [])

    def test_unknown_version_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_site(tmp, self.ROWS)
            self.assertEqual(hide_versions.hide(root, ["9.9.9"], "0.0.1"), [])
            self.assertEqual(verify.structure_errors(root), [])

    def test_read_hidden_comments_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "HIDDEN-VERSIONS"
            self.assertEqual(hide_versions.read_hidden(p), [])
            p.write_text("# 注释\n\n1.4.7\n  # 缩进注释\n0.0.2\n", encoding="utf-8")
            self.assertEqual(hide_versions.read_hidden(p), ["1.4.7", "0.0.2"])


if __name__ == "__main__":
    unittest.main()
