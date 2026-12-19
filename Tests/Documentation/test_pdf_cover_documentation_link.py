from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pymupdf

from tools.docs.fix_pdf_cover_documentation_link import (
    DOCUMENTATION_TEXT,
    DOCUMENTATION_URL,
    fix_cover_documentation_link,
)


class PdfCoverDocumentationLinkTests(unittest.TestCase):
    def make_pdf(self, path: Path) -> None:
        document = pymupdf.open()
        document.new_page(width=595, height=842)
        for index in range(3):
            page = document.new_page(width=595, height=842)
            page.insert_text((50, 100), f"Content page {index + 1}", fontsize=10)
        cover = document[0]
        cover.insert_text((50, 100), DOCUMENTATION_TEXT, fontsize=10)
        text_rect = cover.search_for(DOCUMENTATION_TEXT)[0]
        cover.insert_link({
            "kind": pymupdf.LINK_GOTO,
            "from": text_rect,
            "page": 3,
            "to": pymupdf.Point(50, 50),
        })
        cover.insert_text((50, 150), "GitHub repository", fontsize=10)
        cover.insert_link({
            "kind": pymupdf.LINK_URI,
            "from": pymupdf.Rect(49, 138, 160, 153),
            "uri": "https://github.com/harshn05/EnCarve",
        })
        cover.insert_text((50, 200), "Internal contents link", fontsize=10)
        cover.insert_link({
            "kind": pymupdf.LINK_GOTO,
            "from": pymupdf.Rect(49, 188, 180, 203),
            "page": 1,
            "to": pymupdf.Point(50, 50),
        })
        document.save(path)
        document.close()

    def test_replaces_only_cover_documentation_link_with_external_uri(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "manual.pdf"
            self.make_pdf(pdf_path)
            self.assertEqual(fix_cover_documentation_link(pdf_path), 1)

            document = pymupdf.open(pdf_path)
            cover = document[0]
            text_rect = pymupdf.Rect(cover.search_for(DOCUMENTATION_TEXT)[0])
            documentation_links = [
                link for link in cover.get_links()
                if pymupdf.Rect(link["from"]).intersects(text_rect)
            ]
            self.assertEqual(len(documentation_links), 1)
            self.assertEqual(documentation_links[0]["kind"], pymupdf.LINK_URI)
            self.assertEqual(documentation_links[0]["uri"], DOCUMENTATION_URL)
            self.assertEqual(
                sum(link.get("uri") == "https://github.com/harshn05/EnCarve" for link in cover.get_links()),
                1,
            )
            internal_links = [link for link in cover.get_links() if link["kind"] == pymupdf.LINK_GOTO]
            self.assertEqual(len(internal_links), 1)
            self.assertEqual(internal_links[0]["page"], 1)
            document.close()

    def test_fails_if_documentation_text_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            pdf_path = Path(directory) / "manual.pdf"
            document = pymupdf.open()
            document.new_page()
            document.save(pdf_path)
            document.close()
            with self.assertRaisesRegex(RuntimeError, "found 0"):
                fix_cover_documentation_link(pdf_path)


if __name__ == "__main__":
    unittest.main()
