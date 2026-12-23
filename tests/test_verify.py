import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parents[1] / "scripts" / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verify = load("verify", "verify.py")
policy = load("policy", "check-policy.py")


class VerifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def site(self, root=None):
        root = root or self.root
        root.mkdir(parents=True, exist_ok=True)
        (root / "index.html").write_text('<h1 id="自动建模">正文</h1><a href="#自动建模">链接</a>')
        (root / "sitemap.xml").write_text('<urlset><url><loc>https://docs.example/latest/</loc></url></urlset>')
        (root / "search.json").write_text(json.dumps({"config": {"lang": ["zh"]}}))

    def run_verify(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return verify.main([str(self.root), *args])

    def test_empty_site_fails(self):
        self.assertEqual(self.run_verify(), 1)

    def test_chinese_anchor(self):
        self.site()
        self.assertEqual(self.run_verify(), 0)

    def test_missing_anchor_fails(self):
        self.site()
        (self.root / "index.html").write_text('<a href="#不存在">链接</a>')
        self.assertEqual(self.run_verify(), 1)

    def test_directory_link_and_absolute_prefix(self):
        self.site()
        (self.root / "guide").mkdir()
        (self.root / "guide/index.html").write_text('<h1 id="中文">guide</h1>')
        (self.root / "index.html").write_text('<a href="guide/#中文">guide</a><a href="/latest/guide/#中文">absolute</a>')
        self.assertEqual(self.run_verify(), 0)

    def test_missing_image(self):
        self.site()
        (self.root / "index.html").write_text('<img src="missing.webp">')
        self.assertEqual(self.run_verify(), 1)

    def test_bad_search_json_fails(self):
        self.site()
        for text in ("{", '[]', '{"config":{"lang":["en"]}}'):
            (self.root / "search.json").write_text(text)
            self.assertEqual(self.run_verify(), 1)

    def test_search_disabled_requires_explicit_flag(self):
        self.site()
        (self.root / "search.json").unlink()
        self.assertEqual(self.run_verify(), 1)
        self.assertEqual(self.run_verify("--allow-no-search"), 0)

    def test_multiversion_structure(self):
        self.site(self.root / "1.0.0")
        self.site(self.root / "latest")
        (self.root / "index.html").write_text("redirect")
        (self.root / "versions.json").write_text('[{"version":"1.0.0","aliases":["latest"]}]')
        self.assertEqual(self.run_verify(), 0)
        (self.root / "latest/index.html").unlink()
        self.assertEqual(self.run_verify(), 1)

    def test_malformed_versions(self):
        for text in ('[]', '{}', '[{"version":"../escape"}]', '[{"version":"1.0.0","aliases":["latest","latest"]}]'):
            (self.root / "versions.json").write_text(text)
            self.assertTrue(verify.structure_errors(self.root))

    def test_policy_blocks_instant_fonts_and_sections(self):
        cfg = {"theme": {"features": ["navigation.instant", "navigation.sections"]}}
        errors = policy.policy_errors(cfg, 'fonts.googleapis.com')
        self.assertTrue(any("navigation.instant" in x for x in errors))
        self.assertTrue(any("navigation.sections" in x for x in errors))
        self.assertTrue(any("Google Fonts" in x for x in errors))


if __name__ == "__main__":
    unittest.main()
