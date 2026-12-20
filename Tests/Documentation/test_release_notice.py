from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools" / "docs" / "inject_release_notice.py"
SPEC = importlib.util.spec_from_file_location("encarve_release_notice", SCRIPT)
release_notice = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(release_notice)


class ReleaseNoticeTests(unittest.TestCase):
    RELEASE_URL = "https://github.com/harshn05/EnCarve/releases"
    HOMEPAGE = (
        '<html><body><div class="md-content"><article class="md-content__inner md-typeset">'
        "<h1>EnCarve</h1></article></div></body></html>"
    )

    def test_injects_evergreen_development_notice_into_homepage(self):
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            (site / "index.html").write_text(self.HOMEPAGE, encoding="utf-8")
            target = release_notice.inject_notice(site, self.RELEASE_URL)
            result = target.read_text(encoding="utf-8")

        self.assertIn(release_notice.MARKER, result)
        self.assertIn("EnCarve Development Documentation", result)
        self.assertIn("latest development documentation", result)
        self.assertIn("<code>main</code>", result)
        self.assertIn("release-specific PDF", result)
        self.assertIn(self.RELEASE_URL, result)
        self.assertIn(">GitHub Releases</a>", result)
        self.assertNotIn("is coming", result)
        self.assertNotIn("pre-release", result)
        self.assertLess(result.index(release_notice.MARKER), result.index("<h1>EnCarve</h1>"))

    def test_default_release_url_is_generic_releases_page(self):
        self.assertEqual(release_notice.DEFAULT_RELEASE_URL, self.RELEASE_URL)

    def test_supports_div_based_material_content_container(self):
        html = '<html><body><div class="md-content__inner md-typeset"><h1>Home</h1></div></body></html>'
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            homepage = site / "index.html"
            homepage.write_text(html, encoding="utf-8")
            release_notice.inject_notice(site, self.RELEASE_URL)
            result = homepage.read_text(encoding="utf-8")
        self.assertIn(release_notice.MARKER, result)
        self.assertLess(result.index(release_notice.MARKER), result.index("<h1>Home</h1>"))

    def test_injection_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            homepage = site / "index.html"
            homepage.write_text(self.HOMEPAGE, encoding="utf-8")
            release_notice.inject_notice(site, self.RELEASE_URL)
            release_notice.inject_notice(site, self.RELEASE_URL)
            result = homepage.read_text(encoding="utf-8")
        self.assertEqual(result.count(release_notice.MARKER), 1)
        self.assertEqual(result.count("EnCarve Development Documentation"), 1)

    def test_only_homepage_is_modified(self):
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            (site / "index.html").write_text(self.HOMEPAGE, encoding="utf-8")
            other = site / "getting-started" / "index.html"
            other.parent.mkdir()
            other.write_text(self.HOMEPAGE, encoding="utf-8")
            before = other.read_bytes()
            release_notice.inject_notice(site, self.RELEASE_URL)
            self.assertEqual(other.read_bytes(), before)
            self.assertNotIn(release_notice.MARKER, other.read_text(encoding="utf-8"))

    def test_missing_homepage_fails_clearly(self):
        with tempfile.TemporaryDirectory() as temporary:
            with self.assertRaisesRegex(FileNotFoundError, "Generated homepage not found"):
                release_notice.inject_notice(Path(temporary), self.RELEASE_URL)

    def test_unexpected_material_layout_fails_without_injection(self):
        with tempfile.TemporaryDirectory() as temporary:
            site = Path(temporary)
            homepage = site / "index.html"
            homepage.write_text("<html><body><main>content</main></body></html>", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Could not locate"):
                release_notice.inject_notice(site, self.RELEASE_URL)
            self.assertNotIn(release_notice.MARKER, homepage.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
