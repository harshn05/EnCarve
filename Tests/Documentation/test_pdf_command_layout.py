from __future__ import annotations

import re
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_README = ROOT / "Builders" / "EnCarve-Base" / "README.md"
MSYS2_README = ROOT / "EnCarve-MSYS2" / "README.md"
ITK_PATCH_README = ROOT / "EnCarve-MSYS2" / "ITK_MSYS2_HDF5_Patches_README.md"
ROOT_README = ROOT / "README.md"
TECHNICAL_OVERVIEW = ROOT / "tools" / "docs" / "EnCarve-Technical-Overview.md"
PDF_CSS = ROOT / "tools" / "docs" / "pdf.css"
PDF_BUILD = ROOT / "Build-PDF.cmd"
PDF_VALIDATOR = ROOT / "tools" / "docs" / "validate_pdf_layout.py"


def fenced_block_after(markdown: str, heading: str) -> str:
    heading_position = markdown.index(heading)
    match = re.search(
        r"(?m)^[ \t]*```[^\n]*\n(.*?)^[ \t]*```[ \t]*$",
        markdown[heading_position:],
        re.DOTALL,
    )
    if match is None:
        raise AssertionError(f"No fenced code block follows {heading!r}")
    return textwrap.dedent(match.group(1))


class PdfCommandLayoutTests(unittest.TestCase):
    def assert_lines_fit_pdf_code_width(self, block: str) -> None:
        for number, line in enumerate(block.splitlines(), start=1):
            self.assertLessEqual(
                len(line),
                88,
                f"Code line {number} is too long for reliable PDF rendering: {line}",
            )

    def test_module_summary_tables_use_github_compatible_html_tables(self):
        root_markdown = ROOT_README.read_text(encoding="utf-8")
        overview_markdown = TECHNICAL_OVERVIEW.read_text(encoding="utf-8")

        # GitHub does not process Markdown tables nested inside HTML divs.
        self.assertEqual(root_markdown.count('<div class="module-summary-table">'), 2)
        self.assertEqual(root_markdown.count("<table>"), 2)
        self.assertEqual(root_markdown.count("</table>"), 2)
        self.assertNotIn('<div class="module-summary-table" markdown="1">', root_markdown)

        # The MkDocs-only Technical Overview intentionally retains its
        # Markdown-in-HTML wrappers.
        self.assertEqual(
            overview_markdown.count('<div class="module-summary-table" markdown="1">'),
            2,
        )
        self.assertEqual(overview_markdown.count("</div>"), 2)
        self.assertNotIn("{: .module-summary-table", overview_markdown)

    def test_pdf_css_scopes_no_wrap_to_summary_table_first_columns(self):
        css = PDF_CSS.read_text(encoding="utf-8")
        self.assertIn(".md-typeset .module-summary-table table th:first-child", css)
        self.assertIn(".md-typeset .module-summary-table table td:first-child", css)
        self.assertIn("white-space: nowrap;", css)
        self.assertNotIn("table.module-summary-table", css)

    def test_pdf_build_runs_generated_pdf_layout_validation(self):
        build = PDF_BUILD.read_text(encoding="utf-8")
        validator = PDF_VALIDATOR.read_text(encoding="utf-8")
        self.assertIn("python tools/docs/validate_pdf_layout.py --pdf site/pdf/EnCarve-Documentation.pdf", build)
        self.assertIn("{: .module-summary-table }", validator)
        self.assertIn("Expected module-summary table content is missing", validator)

    def test_base_builder_cmd_example_keeps_option_intact(self):
        markdown = BASE_README.read_text(encoding="utf-8")
        block = fenced_block_after(
            markdown, "### Treat optional package failures as build failures"
        )
        self.assert_lines_fit_pdf_code_width(block)
        self.assertIn("--include-optional", block)
        self.assertTrue(block.splitlines()[0].endswith("^"))
        self.assertTrue(block.splitlines()[1].endswith("^"))

    def test_msys2_pacman_command_wraps_only_between_package_items(self):
        markdown = MSYS2_README.read_text(encoding="utf-8")
        # The manual procedure is now explicitly numbered. Keep the test
        # anchored to the semantic step heading rather than the old wording.
        block = fenced_block_after(
            markdown, "4. **Install the required packages.**"
        )
        self.assert_lines_fit_pdf_code_width(block)
        joined = re.sub(r"\\\n\s*", "", block)
        for package in (
            "mingw-w64-ucrt-x86_64-{vtk,itk,muparser",
            "gcc-fortran",
            "anari-sdk",
            "nlohmann-json",
            "git-gui",
            "qt-creator",
            "llvm-openmp,conduit}",
        ):
            self.assertIn(package, joined)

    def test_itk_patch_sed_commands_keep_expressions_contiguous_and_pdf_friendly(self):
        markdown = ITK_PATCH_README.read_text(encoding="utf-8")
        blocks = re.findall(
            r"(?m)^[ \t]*```bash[ \t]*\n(.*?)^[ \t]*```[ \t]*$",
            markdown,
            re.DOTALL,
        )
        blocks = [textwrap.dedent(block).strip("\n") for block in blocks]
        sed_blocks = [block for block in blocks if block.startswith("sed -i")]
        self.assertEqual(len(sed_blocks), 3)

        expected_expressions = (
            's/IMPORTED_LINK_DEPENDENT_LIBRARIES_RELEASE "hdf5_cpp-shared;hdf5-shared;hdf5_hl-shared"/IMPORTED_LINK_DEPENDENT_LIBRARIES_RELEASE "hdf5_cpp;hdf5;hdf5_hl"/g',
            '/INTERFACE_LINK_LIBRARIES "hdf5_cpp-shared;hdf5-shared;hdf5_hl-shared/s/hdf5_cpp-shared;hdf5-shared;hdf5_hl-shared/hdf5_cpp;hdf5;hdf5_hl/',
            's/set(ITKHDF5_LIBRARIES "hdf5_cpp-shared;hdf5-shared;hdf5_hl-shared")/set(ITKHDF5_LIBRARIES "hdf5_cpp;hdf5;hdf5_hl")/',
        )
        for block, expected in zip(sed_blocks, expected_expressions):
            self.assert_lines_fit_pdf_code_width(block)
            self.assertIn("\\\n", block)
            joined = block.replace("'\\\n'", "")
            self.assertIn("'" + expected + "'", joined)

    def test_sed_examples_keep_each_expression_semantically_contiguous(self):
        markdown = MSYS2_README.read_text(encoding="utf-8")
        blocks = re.findall(
            r"(?m)^[ \t]*```bash[ \t]*\n(.*?)^[ \t]*```[ \t]*$",
            markdown,
            re.DOTALL,
        )
        blocks = [textwrap.dedent(block).lstrip() for block in blocks]
        sed_blocks = [block for block in blocks if block.startswith("sed -i")]
        self.assertEqual(len(sed_blocks), 3)
        for block in sed_blocks:
            self.assert_lines_fit_pdf_code_width(block)
        for block in (sed_blocks[0], sed_blocks[2]):
            joined = block.replace("'\\\n'", "")
            self.assertEqual(joined.count("'"), 2)
        first_expression = sed_blocks[0].replace("'\\\n'", "")
        third_expression = sed_blocks[2].replace("'\\\n'", "")
        self.assertIn("hdf5_cpp-shared;hdf5-shared;hdf5_hl-shared", first_expression)
        self.assertIn('"hdf5_cpp;hdf5;hdf5_hl"/g', first_expression)
        self.assertIn("hdf5_cpp-shared;hdf5-shared;hdf5_hl-shared", third_expression)
        self.assertIn('"hdf5_cpp;hdf5;hdf5_hl")/', third_expression)


if __name__ == "__main__":
    unittest.main()
