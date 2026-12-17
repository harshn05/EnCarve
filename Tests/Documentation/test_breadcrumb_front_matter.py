from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "tools" / "docs" / "build_docs.py"
SPEC = importlib.util.spec_from_file_location("build_docs_breadcrumb_front_matter", SCRIPT)
build_docs = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(build_docs)


class FrontMatterBreadcrumbTests(unittest.TestCase):
    def test_explicit_front_matter_title_overrides_filename_fallback(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "EnCarve-MSYS2" / "ITK_MSYS2_HDF5_Patches_README.md"
            source.parent.mkdir(parents=True)
            markdown = (
                '---\ntitle: "ITK 5.4.x + HDF5 Compatibility Fix for MSYS2 UCRT64"\n---\n'
                "# ITK 5.4.x + HDF5 Compatibility Fix for MSYS2 UCRT64\n"
            )
            source.write_text(markdown, encoding="utf-8")
            breadcrumb = build_docs.source_breadcrumb(source, root, markdown=markdown)
            self.assertIn(
                "EnCarve / EnCarve Runtime Modules / EnCarve-MSYS2 / "
                "ITK 5.4.x + HDF5 Compatibility Fix for MSYS2 UCRT64",
                breadcrumb,
            )
            self.assertIn("Source: `EnCarve-MSYS2/ITK_MSYS2_HDF5_Patches_README.md`", breadcrumb)

    def test_explicit_front_matter_title_is_used_for_compatibility_note(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "EnCarve-MSYS2" / "ITK_MSYS2_HDF5_Patches_COMPATIBILITY.md"
            source.parent.mkdir(parents=True)
            markdown = '---\ntitle: "ITK/HDF5 Patch Compatibility Note"\n---\n\n# Compatibility\n'
            source.write_text(markdown, encoding="utf-8")
            breadcrumb = build_docs.source_breadcrumb(source, root, markdown=markdown)
            self.assertIn("ITK/HDF5 Patch Compatibility Note", breadcrumb)
            self.assertNotIn("Itk Msys2 Hdf5 Patches Compatibility", breadcrumb)

    def test_filename_fallback_remains_when_front_matter_title_is_absent(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "EnCarve-MSYS2" / "Example_Guide.md"
            source.parent.mkdir(parents=True)
            markdown = "# A different H1\n\nBody\n"
            breadcrumb = build_docs.source_breadcrumb(source, root, markdown=markdown)
            self.assertIn("Example Guide", breadcrumb)
            self.assertNotIn("A different H1", breadcrumb)

    def test_staging_uses_front_matter_title_and_preserves_source_filename(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "EnCarve-MSYS2" / "ITK_MSYS2_HDF5_Patches_README.md"
            source.parent.mkdir(parents=True)
            markdown = '---\ntitle: "ITK 5.4.x + HDF5 Compatibility Fix for MSYS2 UCRT64"\n---\n\n# Guide\n'
            source.write_text(markdown, encoding="utf-8")
            (root / "README.md").write_text("# Home\n", encoding="utf-8")
            build_docs.stage_documentation(root)
            staged = (root / "docs" / "EnCarve-MSYS2" / "ITK_MSYS2_HDF5_Patches_README.md").read_text(encoding="utf-8")
            self.assertIn("ITK 5.4.x + HDF5 Compatibility Fix for MSYS2 UCRT64", staged)
            self.assertIn("Source: `EnCarve-MSYS2/ITK_MSYS2_HDF5_Patches_README.md`", staged)
            self.assertEqual(source.read_text(encoding="utf-8"), markdown)


if __name__ == "__main__":
    unittest.main()
