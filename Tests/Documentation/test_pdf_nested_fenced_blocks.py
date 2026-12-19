from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MSYS2_README = ROOT / "EnCarve-MSYS2" / "README.md"
ITK_PATCH_README = ROOT / "EnCarve-MSYS2" / "ITK_MSYS2_HDF5_Patches_README.md"


class PdfNestedFenceTests(unittest.TestCase):
    def test_manual_itk_patch_commands_are_fully_indented_nested_fences(self):
        markdown = MSYS2_README.read_text(encoding="utf-8")
        # Follow the current numbered manual-setup section. The detailed
        # commands remain nested under step 7 in the main README.
        start = markdown.index("7. **Apply the ITK/HDF5 patches.**")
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

    def test_patch_guide_retains_three_complete_manual_patch_commands(self):
        markdown = ITK_PATCH_README.read_text(encoding="utf-8")
        blocks = re.findall(
            r"(?m)^[ \t]*```bash[ \t]*\n(.*?)^[ \t]*```[ \t]*$",
            markdown,
            re.DOTALL,
        )
        sed_blocks = [block for block in blocks if block.startswith("sed -i")]
        self.assertEqual(len(sed_blocks), 3)
        for target in (
            "ITKTargets-release.cmake",
            "ITKTargets.cmake",
            "ITKHDF5.cmake",
        ):
            self.assertIn(target, markdown)


if __name__ == "__main__":
    unittest.main()
