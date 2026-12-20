from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools" / "docs" / "build_docs.py"
SPEC = importlib.util.spec_from_file_location("build_docs_editorial_cleanup", SCRIPT)
build_docs = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(build_docs)


class EditorialCleanupTests(unittest.TestCase):
    def test_verification_record_uses_current_project_evidence_only(self):
        text = (ROOT / "tools" / "docs" / "FIRST-RUN-VERIFICATION.md").read_text(encoding="utf-8")
        internal = (ROOT / "tools" / "docs" / "verification-evidence-internal.txt").read_text(encoding="utf-8")

        for document in (text, internal):
            self.assertNotIn("windev", document.casefold())
            self.assertNotIn("WinDev-Builds", document)

        self.assertIn("EnCarve-Base (Minimal) + EnCarve-MSYS2 (Minimal) + EnCarve-Python (Minimal)", text)
        self.assertIn("Approx. 654 MB", text)
        self.assertIn("4.5 min", text)
        self.assertIn("EnCarve-Base (Minimal)", internal)
        self.assertIn("EnCarve-MSYS2 (Minimal)", internal)
        self.assertIn("EnCarve-Python (Minimal)", internal)
        self.assertIn("20 December 2026", internal)

    def test_en_c_arve_meaning_is_on_homepage_and_technical_overview_breadcrumb_remains_human_readable(self):
        readme_path = ROOT / "README.md"
        readme_text = readme_path.read_text(encoding="utf-8")
        overview_path = ROOT / "tools" / "docs" / "EnCarve-Technical-Overview.md"
        overview_text = overview_path.read_text(encoding="utf-8")

        self.assertIn("## The Meaning Behind EnCarve", readme_text)
        self.assertIn("precision, modularity, integration, and consistency", readme_text)
        self.assertNotIn("precision, modularity, integration, and reproducibility", readme_text)
        self.assertNotIn("The Meaning Behind EnCarve", overview_text)
        self.assertNotIn("precision, modularity, integration, and consistency", overview_text)
        self.assertNotIn("precision, modularity, integration, and reproducibility", overview_text)

        self.assertTrue(overview_text.startswith('---\ntitle: "EnCarve Technical Overview"\n---\n'))
        breadcrumb = build_docs.source_breadcrumb(overview_path, ROOT, markdown=overview_text)
        self.assertIn("EnCarve Technical Overview", breadcrumb)
        self.assertNotIn("Encarve-Technical-Overview", breadcrumb)

    def test_first_run_guide_does_not_repeat_terminal_selection_paragraph(self):
        text = (ROOT / "GETTING-STARTED.md").read_text(encoding="utf-8")
        self.assertNotIn("Windows Terminal is selected automatically if no selection is made within three seconds.", text)

    def test_general_build_objective_uses_consistent_wording(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("- Make builds consistent and verifiable.", text)
        self.assertNotIn("- Make builds reproducible and verifiable.", text)

    def test_base_design_principle_uses_consistent_wording(self):
        text = (ROOT / "Builders" / "EnCarve-Base" / "Build" / "README.md").read_text(encoding="utf-8")
        self.assertIn("- Keep modules independent and consistent.", text)
        self.assertNotIn("- Keep modules independent and reproducible.", text)

    def test_msys2_evolution_uses_consistent_wording(self):
        text = (ROOT / "EnCarve-MSYS2" / "Evolution.md").read_text(encoding="utf-8")
        self.assertIn("in a consistent, independently buildable, and portable module", text)
        self.assertNotIn("in a reproducible, independently buildable, and portable module", text)

    def test_pinned_bootstrap_reproducibility_claim_is_preserved(self):
        text = (ROOT / "Builders" / "EnCarve-Base" / "Build" / "README.md").read_text(encoding="utf-8")
        self.assertIn("pinned `bootstrap.cmd` for the reproducible normal builder path", text)

    def test_first_run_record_has_stable_commit_provenance_without_commit_count(self):
        verification = (ROOT / "tools" / "docs" / "FIRST-RUN-VERIFICATION.md").read_text(encoding="utf-8")
        internal = (ROOT / "tools" / "docs" / "verification-evidence-internal.txt").read_text(encoding="utf-8")
        for document in (verification, internal):
            self.assertIn("8defbeffbe61c918a72dc7dee0429aadd4825d99", document)
            self.assertNotIn("0bffd13754a4b67aca9953850ba37398ea66fa34", document)
            self.assertNotIn("PDF generation commit", document)
            self.assertIn("PDF regeneration", document)
            self.assertIn("builder", document.casefold())
            self.assertIn("runtime", document.casefold())
            self.assertIn("repeat the relevant verification", document)

    def test_readme_reflects_completed_five_module_minimal_verification(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("21 December 2026 updated PASS record", text)
        self.assertIn("successful build and integrated deployment of all five Minimal modules", text)
        self.assertNotIn("A fresh verification run is required", text)
        self.assertNotIn("preliminary build observations", text)

    def test_first_run_verification_states_build_all_scope_and_full_mode_reference_wording(self):
        text = (ROOT / "tools" / "docs" / "FIRST-RUN-VERIFICATION.md").read_text(encoding="utf-8")
        self.assertIn("The later `Build-All.cmd` rerun also completed successfully", text)
        self.assertIn("Full mode was not run as part of this update; the Full-mode figures remain reference estimates only.", text)
        self.assertIn("The 21 December orchestration rerun is anchored to source revision `f455e1bcd4be19a507db47fe7d2bd23a11ed882a`.", text)
        self.assertNotIn("The `Build-All.cmd` orchestration workflow was not exercised as part of this verification.", text)
        self.assertNotIn("The Full-mode figures below are reference estimates. Full mode was not part of this verification.", text)
        self.assertIn("They are not claimed as freshly rerun or verified on 21 December 2026.", text)

    def test_base_builder_tar_path_uses_single_backslashes(self):
        text = (ROOT / "Builders" / "EnCarve-Base" / "README.md").read_text(encoding="utf-8")
        self.assertIn("`%SystemRoot%\\System32\\tar.exe`", text)  # Python literal represents single backslashes
        self.assertNotIn("`%SystemRoot%\\\\System32\\\\tar.exe`", text)

    def test_first_run_guide_integrates_terminal_choices_without_orphan_table(self):
        text = (ROOT / "GETTING-STARTED.md").read_text(encoding="utf-8")
        self.assertIn("Choose Windows Terminal, ConEmu, or Alacritty + Zellij", text)
        self.assertNotIn("## Terminal choices", text)
        self.assertNotIn("| Option | Terminal |", text)

    def test_pdf_markdown_lists_are_separated_from_prose(self):
        command_reference = (ROOT / "COMMAND-REFERENCE.md").read_text(encoding="utf-8")
        tools = (ROOT / "EnCarve-Base" / "_Tools" / "README.md").read_text(encoding="utf-8")
        verification = (ROOT / "tools" / "docs" / "FIRST-RUN-VERIFICATION.md").read_text(encoding="utf-8")
        self.assertIn("exit code `2`.\n\n- A failed build", command_reference)
        self.assertIn("It:\n\n- Launches the local", tools)
        self.assertIn("It defines:\n\n- Package enablement", tools)
        self.assertIn("The operator additionally confirmed:\n\n-", verification)


if __name__ == "__main__":
    unittest.main()
