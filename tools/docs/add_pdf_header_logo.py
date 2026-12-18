#!/usr/bin/env python3
"""Add the EnCarve icon before the running PDF header title."""

from __future__ import annotations

import argparse
import os
import tempfile
from pathlib import Path

import pymupdf

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PDF = REPOSITORY_ROOT / "site" / "pdf" / "EnCarve-Documentation.pdf"
DEFAULT_LOGO = REPOSITORY_ROOT / "tools" / "docs" / "assets" / "EnCarve-icon.png"

# The exporter places the left running header at x=51 pt, baseline y=28.8 pt.
# The 10 pt icon sits immediately before it, without changing the title layout.
LOGO_RECT = pymupdf.Rect(38.5, 19.3, 48.5, 29.3)
HEADER_TITLE = "EnCarve Documentation"


def add_header_logo(pdf_path: Path, logo_path: Path = DEFAULT_LOGO) -> int:
    """Place the repository's EnCarve icon before the header title on content pages."""
    pdf_path = pdf_path.resolve()
    logo_path = logo_path.resolve()
    if not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    if not logo_path.is_file():
        raise FileNotFoundError(f"EnCarve header logo not found: {logo_path}")

    document = pymupdf.open(pdf_path)
    if len(document) < 2:
        document.close()
        raise ValueError("Expected a cover page followed by at least one content page.")

    pages_updated = 0
    temporary_path: Path | None = None
    try:
        for page_number in range(1, len(document)):
            page = document[page_number]
            if not page.search_for(HEADER_TITLE):
                raise RuntimeError(
                    f"Header title {HEADER_TITLE!r} was not found on PDF page {page_number + 1}."
                )
            page.insert_image(LOGO_RECT, filename=str(logo_path), overlay=True, keep_proportion=True)
            pages_updated += 1

        with tempfile.NamedTemporaryFile(
            prefix=f"{pdf_path.stem}.", suffix=".tmp.pdf", dir=pdf_path.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
        document.save(temporary_path, garbage=4, deflate=True)
    finally:
        document.close()

    assert temporary_path is not None
    os.replace(temporary_path, pdf_path)
    return pages_updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF, help="PDF to post-process")
    parser.add_argument("--logo", type=Path, default=DEFAULT_LOGO, help="EnCarve PNG icon")
    args = parser.parse_args(argv)
    pages = add_header_logo(args.pdf, args.logo)
    print(f"Added the EnCarve header icon to {pages} content pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
