from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import pymupdf

from tools.docs.add_pdf_header_logo import HEADER_TITLE, LOGO_RECT, add_header_logo


class PdfHeaderLogoTests(unittest.TestCase):
    def make_logo(self, path: Path) -> None:
        pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 16, 16), 0)
        pixmap.clear_with(0x334466)
        pixmap.save(path)

    def make_pdf(self, path: Path) -> None:
        doc = pymupdf.open()
        for index in range(3):
            page = doc.new_page(width=595, height=842)
            page.insert_text((51, 28.8), HEADER_TITLE, fontsize=8)
            page.insert_text((490, 28.8), "Section title", fontsize=7.5)
            page.insert_text((63, 65), f"Page {index + 1}", fontsize=11)
        doc.save(path)
        doc.close()

    def test_adds_logo_before_title_on_each_non_cover_page(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            pdf_path = folder / "manual.pdf"
            logo_path = folder / "logo.png"
            self.make_pdf(pdf_path)
            self.make_logo(logo_path)

            self.assertEqual(add_header_logo(pdf_path, logo_path), 2)

            doc = pymupdf.open(pdf_path)
            self.assertEqual(len(doc[0].get_images()), 0)
            for page in doc[1:]:
                self.assertIn(HEADER_TITLE, page.get_text())
                images = page.get_images()
                self.assertEqual(len(images), 1)
                rects = page.get_image_rects(images[0][0])
                self.assertEqual(len(rects), 1)
                self.assertAlmostEqual(rects[0].x0, LOGO_RECT.x0, delta=0.1)
                self.assertLess(rects[0].x1, 51)
                title_rect = page.search_for(HEADER_TITLE)[0]
                self.assertLess(rects[0].x1, title_rect.x0)
            doc.close()

    def test_fails_when_header_title_is_missing(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            pdf_path = folder / "manual.pdf"
            logo_path = folder / "logo.png"
            self.make_logo(logo_path)
            doc = pymupdf.open()
            doc.new_page()
            page = doc.new_page()
            page.insert_text((50, 100), "No running title")
            doc.save(pdf_path)
            doc.close()

            with self.assertRaisesRegex(RuntimeError, "was not found"):
                add_header_logo(pdf_path, logo_path)


if __name__ == "__main__":
    unittest.main()
