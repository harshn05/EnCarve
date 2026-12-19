#!/usr/bin/env python3
"""Restore the cover's project-documentation hyperlink as an external PDF URI."""

from __future__ import annotations

import argparse
import os
import tempfile
from pathlib import Path

import pymupdf

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PDF = REPOSITORY_ROOT / "site" / "pdf" / "EnCarve-Documentation.pdf"
DOCUMENTATION_TEXT = "harshn05.github.io/EnCarve/"
DOCUMENTATION_URL = "https://harshn05.github.io/EnCarve/"


def fix_cover_documentation_link(pdf_path: Path) -> int:
    """Replace only the incorrect link over the cover documentation text."""
    pdf_path = pdf_path.resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    document = pymupdf.open(pdf_path)
    temporary_path: Path | None = None
    try:
        if len(document) < 1:
            raise ValueError("PDF has no cover page.")

        page = document[0]
        text_rects = page.search_for(DOCUMENTATION_TEXT)
        if len(text_rects) != 1:
            raise RuntimeError(
                f"Expected exactly one occurrence of {DOCUMENTATION_TEXT!r} "
                f"on the cover; found {len(text_rects)}."
            )
        target_rect = pymupdf.Rect(text_rects[0])
        target_rect.x0 -= 1.0
        target_rect.x1 += 1.0
        target_rect.y0 -= 1.0
        target_rect.y1 += 1.0

        links = page.get_links()
        overlapping = []
        for link in links:
            link_rect = pymupdf.Rect(link.get("from", (0, 0, 0, 0)))
            if link_rect.intersects(target_rect):
                overlapping.append(link)

        # Remove only annotations overlapping the documentation label.
        for link in overlapping:
            page.delete_link(link)

        page.insert_link({
            "kind": pymupdf.LINK_URI,
            "from": target_rect,
            "uri": DOCUMENTATION_URL,
        })

        with tempfile.NamedTemporaryFile(
            prefix=f"{pdf_path.stem}.", suffix=".tmp.pdf",
            dir=pdf_path.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        document.save(temporary_path, garbage=4, deflate=True)
    finally:
        document.close()

    assert temporary_path is not None
    os.replace(temporary_path, pdf_path)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF, help="PDF to post-process")
    args = parser.parse_args(argv)
    fix_cover_documentation_link(args.pdf)
    print(f"Verified external cover documentation link: {DOCUMENTATION_URL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
