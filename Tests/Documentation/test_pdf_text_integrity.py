from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PREPARER_PATH = ROOT / "tools" / "docs" / "prepare_pdf_content.py"
VALIDATOR_PATH = ROOT / "tools" / "docs" / "validate_pdf_layout.py"
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "docs.yml"


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PdfTextIntegrityTests(unittest.TestCase):
    def test_staged_pacman_command_is_wrapped_at_package_boundaries(self):
        preparer = load_module(PREPARER_PATH, "prepare_pdf_content")
        with tempfile.TemporaryDirectory() as temporary:
            docs = Path(temporary)
            module_docs = docs / "EnCarve-MSYS2"
            module_docs.mkdir()
            readme = module_docs / "README.md"
            readme.write_text(
                "Install these packages:\n\n"
                "    ```bash\n"
                "    pacman -S \\\n"
                "      mingw-w64-ucrt-x86_64-{gcc,gcc-fortran,anari-sdk,git-gui,clang-tools-extra,llvm-openmp,conduit}\n"
                "    ```\n",
                encoding="utf-8",
            )

            self.assertTrue(preparer.prepare_documentation(docs))
            result = readme.read_text(encoding="utf-8")
            block = result.split("```bash", 1)[1].split("```", 1)[0]
            lines = [line.strip() for line in block.splitlines() if line.strip()]
            self.assertTrue(all(len(line) <= preparer.MAX_CODE_LINE_LENGTH for line in lines))
            for package in preparer.REQUIRED_PACKAGES:
                self.assertIn(package, result)
            self.assertFalse(preparer.prepare_documentation(docs))

    def test_pdf_validator_checks_control_characters_and_package_tokens(self):
        source = VALIDATOR_PATH.read_text(encoding="utf-8")
        self.assertIn('"\\x02" in full_text', source)
        self.assertIn('"\\ufffd" in full_text', source)
        for package in ("gcc-fortran", "anari-sdk", "git-gui", "clang-tools-extra"):
            self.assertIn(package, source)
        self.assertIn("unrar\\s+\\\\", source)

    def test_github_pages_build_runs_pdf_integrity_validation(self):
        workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertIn("python tools/docs/prepare_pdf_content.py --docs-root docs", workflow)
        self.assertIn(
            "python tools/docs/validate_pdf_layout.py --pdf site/pdf/EnCarve-Documentation.pdf",
            workflow,
        )


if __name__ == "__main__":
    unittest.main()
