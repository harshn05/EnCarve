from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pymupdf


VISIBLE_MARKERS = (
    "{: .module-summary-table }",
    "{: .module-summary-table}",
)
REQUIRED_TABLE_LABELS = (
    "Runtime module",
    "Principal contents",
    "Minimal mode",
    "Full mode",
    "EnCarve-Base",
    "EnCarve-MSYS2",
    "EnCarve-Python",
    "EnCarve-ToolChains",
    "EnCarve-DotNet",
)
REQUIRED_MSYS2_PACKAGES = (
    "gcc-fortran",
    "anari-sdk",
    "git-gui",
    "clang-tools-extra",
)
QUICK_START_LINK_LABELS = (
    "EnCarve First-Run Guide",
    "First-Run Verification Record",
    "EnCarve Command Reference",
)


def quick_start_link_errors(full_text: str) -> list[str]:
    """Check Quick Start links only within their own PDF section.

    Other sections may legitimately mention these links in a different order.
    PDF text extraction preserves creator order, so scope this check to the
    bounded Quick Start section rather than searching the entire document.
    """
    heading = re.search(r"(?m)^\s*Quick Start\s*$", full_text)
    if heading is None:
        return ["Could not locate the Quick Start section in the PDF."]

    section_start = heading.end()
    next_heading = re.search(
        r"(?m)^\s*Minimal Base \+ Python path\s*$",
        full_text[section_start:],
    )
    section_end = (
        section_start + next_heading.start()
        if next_heading is not None
        else len(full_text)
    )
    section_text = full_text[section_start:section_end]

    positions = [section_text.find(label) for label in QUICK_START_LINK_LABELS]
    errors = []
    for label, position in zip(QUICK_START_LINK_LABELS, positions):
        if position < 0:
            errors.append(f"Quick Start navigation item is missing from the PDF: {label}")

    present = [position for position in positions if position >= 0]
    if len(present) == len(QUICK_START_LINK_LABELS) and present != sorted(present):
        errors.append("Quick Start navigation items are not in their documented order.")
    return errors


def validate_pdf(pdf_path: Path) -> list[str]:
    if not pdf_path.is_file():
        return [f"PDF does not exist: {pdf_path}"]

    errors: list[str] = []
    with pymupdf.open(pdf_path) as document:
        if not document.page_count:
            return ["PDF contains no pages."]

        page_text = [page.get_text("text") for page in document]
        full_text = "\n".join(page_text)

        if "\x02" in full_text:
            errors.append(
                "PDF text contains U+0002 control characters; check print-time "
                "hyphenation and code wrapping."
            )
        if "\ufffd" in full_text:
            errors.append(
                "PDF text contains Unicode replacement characters (U+FFFD)."
            )

        errors.extend(quick_start_link_errors(full_text))

        for marker in VISIBLE_MARKERS:
            if marker in full_text:
                errors.append(
                    "A Markdown table-attribute marker is visible in the PDF: "
                    f"{marker}"
                )

        for label in REQUIRED_TABLE_LABELS:
            if label not in full_text:
                errors.append(
                    f"Expected module-summary table content is missing: {label}"
                )

        start = full_text.find("pacman -S")
        end = full_text.find("pacman -R", start + 1) if start >= 0 else -1
        if start < 0 or end < 0:
            errors.append("Could not locate the MSYS2 pacman install command in PDF text.")
        else:
            command_text = full_text[start:end]
            for package in REQUIRED_MSYS2_PACKAGES:
                if package not in command_text:
                    errors.append(
                        "MSYS2 pacman command is split or corrupted in the PDF: "
                        f"{package}"
                    )
            if not re.search(r"\bunrar\s+\\", command_text):
                errors.append(
                    "The pacman continuation after 'unrar' is not preserved on the same line."
                )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check generated EnCarve PDF text integrity and layout markers."
    )
    parser.add_argument("--pdf", required=True, type=Path)
    args = parser.parse_args()

    errors = validate_pdf(args.pdf)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(
        "PDF validation passed: text integrity, MSYS2 package command, "
        "Quick Start links, and module-summary content are intact."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
