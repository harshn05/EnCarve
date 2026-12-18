from __future__ import annotations

import importlib.util
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


timestamp = load_module("generate_pdf_timestamp", ROOT / "tools/docs/generate_pdf_timestamp.py")
commit_header = load_module("add_pdf_commit_header", ROOT / "tools/docs/add_pdf_commit_header.py")
TEST_SHA = "54bb17e6ef7592e15aef1a33b8f353eb7423f877"


class PdfTimestampTests(unittest.TestCase):
    def test_generates_timestamp_in_ist(self):
        fixed = datetime(2026, 12, 6, 15, 15, tzinfo=timezone.utc)
        css = timestamp.generate_timestamp_css(fixed)
        self.assertIn('content: "Build: 06 December 2026, 20:45 IST";', css)

    def test_naive_datetime_is_treated_as_ist(self):
        fixed = datetime(2026, 12, 6, 20, 45)
        css = timestamp.generate_timestamp_css(fixed)
        self.assertIn('content: "Build: 06 December 2026, 20:45 IST";', css)


class PdfCommitHeaderTests(unittest.TestCase):
    def make_pdf(self, path: Path) -> None:
        doc = pymupdf.open()
        for label in ("Cover page", "Content page one", "Content page two"):
            page = doc.new_page(width=595, height=842)
            page.insert_text((51, 28.8), "EnCarve Documentation", fontsize=8)
            page.insert_text((490, 28.8), "Section title", fontsize=7.5)
            if label != "Cover page":
                page.insert_text((51, 810), commit_header.AUTHOR_NAME, fontsize=7.5)
            page.insert_text((63, 65), label, fontsize=11)
        doc.save(path)
        doc.close()

    def test_rejects_short_sha(self):
        with self.assertRaises(ValueError):
            commit_header.resolve_commit_sha("54bb17e")

    def test_adds_centered_clickable_link_to_each_non_cover_page(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "test.pdf"
            self.make_pdf(pdf_path)
            updated = commit_header.add_commit_header(pdf_path, TEST_SHA)

            self.assertEqual(updated, 2)
            doc = pymupdf.open(pdf_path)
            self.assertNotIn("Source commit:", doc[0].get_text())

            expected_url = f"{commit_header.REPOSITORY_URL}/tree/{TEST_SHA}"
            for page in doc[1:]:
                self.assertIn("Source commit:", page.get_text())
                self.assertIn(TEST_SHA[:7], page.get_text())
                links = [link for link in page.get_links() if link.get("uri") == expected_url]
                self.assertEqual(len(links), 1)
                rect = pymupdf.Rect(links[0]["from"])
                self.assertGreater(rect.x0, page.rect.width / 2)
                self.assertLess(rect.x1, page.rect.width / 2 + 60)

                words = page.get_text("words")
                label_words = [word for word in words if word[4] in {"Source", "commit:", TEST_SHA[:7]}]
                self.assertTrue(label_words)
                x0 = min(word[0] for word in label_words)
                x1 = max(word[2] for word in label_words)
                self.assertAlmostEqual((x0 + x1) / 2, page.rect.width / 2, delta=0.5)
            doc.close()

    def test_adds_author_website_link_to_each_non_cover_footer(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "test.pdf"
            self.make_pdf(pdf_path)
            updated = commit_header.add_author_website_links(pdf_path)

            self.assertEqual(updated, 2)
            doc = pymupdf.open(pdf_path)
            self.assertNotIn(commit_header.AUTHOR_NAME, doc[0].get_text())
            for page in doc[1:]:
                self.assertIn(commit_header.AUTHOR_NAME, page.get_text())
                links = [
                    link for link in page.get_links()
                    if link.get("uri") == commit_header.AUTHOR_WEBSITE_URL
                ]
                self.assertEqual(len(links), 1)
                link_rect = pymupdf.Rect(links[0]["from"])
                name_rect = page.search_for(commit_header.AUTHOR_NAME)[0]
                self.assertTrue(link_rect.contains(name_rect))
            doc.close()

    def test_fails_if_author_footer_is_missing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "test.pdf"
            doc = pymupdf.open()
            doc.new_page()
            page = doc.new_page()
            page.insert_text((50, 100), "No author footer")
            doc.save(pdf_path)
            doc.close()
            with self.assertRaisesRegex(RuntimeError, "was not found"):
                commit_header.add_author_website_links(pdf_path)


if __name__ == "__main__":
    unittest.main()
