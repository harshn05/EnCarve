from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MSYS2_README = ROOT / "EnCarve-MSYS2" / "README.md"


class PdfNestedFenceTests(unittest.TestCase):
    def test_manual_itk_patch_commands_are_fully_indented_nested_fences(self):
        markdown = MSYS2_README.read_text(encoding="utf-8")
        start = markdown.index("Apply the ITK/HDF5 patches:")
        end = markdown.index("These patches are necessary", start)
        section = markdown[start:end]

        fences = re.findall(
            r"(?m)^([ ]*)```bash[ ]*\n(.*?)^([ ]*)```[ ]*$",
            section,
            re.DOTALL,
        )
        self.assertEqual(len(fences), 3, "Expected exactly three manual patch command blocks.")

        for opening_indent, body, closing_indent in fences:
            self.assertEqual(len(opening_indent), 4, "Opening fence must belong to the ordered-list item.")
            self.assertEqual(len(closing_indent), 4, "Closing fence must belong to the ordered-list item.")
            for number, line in enumerate(body.splitlines(), start=1):
                if line.strip():
                    self.assertTrue(
                        line.startswith("    "),
                        f"Nested fenced-code line {number} is not indented with its list item: {line!r}",
                    )

        # Keep the shell commands themselves unchanged while fixing Markdown structure.
        for target in (
            "ITKTargets-release.cmake",
            "ITKTargets.cmake",
            "ITKHDF5.cmake",
        ):
            self.assertIn(target, section)


if __name__ == "__main__":
    unittest.main()
