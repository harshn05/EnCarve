from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
README = (ROOT / "README.md").read_text(encoding="utf-8")
REFERENCE = (ROOT / "COMMAND-REFERENCE.md").read_text(encoding="utf-8")
GETTING_STARTED = (ROOT / "GETTING-STARTED.md").read_text(encoding="utf-8")
PACKAGER = (ROOT / "Packager" / "README.md").read_text(encoding="utf-8")
BUILD_ALL = (ROOT / "Build-All.cmd").read_text(encoding="utf-8")


class BuildAllDocumentationTests(unittest.TestCase):
    def test_root_readme_introduces_orchestrator(self):
        self.assertIn("### Build with the top-level orchestrator", README)
        self.assertIn("[Build-All Orchestrator reference](COMMAND-REFERENCE.md#build-all-orchestrator)", README)

    def test_command_reference_documents_all_supported_switches(self):
        self.assertIn("## Build-All Orchestrator", REFERENCE)
        for command in (
            "Build-All.cmd",
            "Build-All.cmd --full",
            "Build-All.cmd --starter",
            "Build-All.cmd --starter --full",
            "Build-All.cmd --package",
            "Build-All.cmd --starter --package",
            "Build-All.cmd --package-only",
            "Build-All.cmd --starter --package-only",
        ):
            self.assertIn(command, REFERENCE)

    def test_command_reference_explains_selection_and_failure_contract(self):
        for phrase in (
            "EnCarve-Base is mandatory",
            "optional modules",
            "Starter mode requires all three builders",
            "temporarily moved",
            "does not invoke any `Build.cmd`",
            "exit code `0`",
        ):
            self.assertIn(phrase, REFERENCE)

    def test_package_only_documentation_matches_batch_entry_point(self):
        self.assertIn("--package-only", BUILD_ALL)
        self.assertIn("PACKAGE_ONLY", BUILD_ALL)
        self.assertIn("Package-only operation", REFERENCE)
        self.assertIn("does not run `Deploy.cmd`", REFERENCE)

    def test_starter_scope_and_archive_side_effect_are_documented(self):
        self.assertIn("EnCarve-ToolChains", REFERENCE)
        self.assertIn("EnCarve-DotNet", REFERENCE)
        self.assertIn("old release archives may be removed", REFERENCE)
        self.assertIn("Starter Pack selector", PACKAGER)

    def test_first_run_guide_links_to_orchestrator(self):
        self.assertIn("## Automated build and repeat packaging", GETTING_STARTED)
        self.assertIn("COMMAND-REFERENCE.md#build-all-orchestrator", GETTING_STARTED)

    def test_packager_readme_cross_references_package_only(self):
        self.assertIn("## Using Build-All for repeat packaging", PACKAGER)
        self.assertIn("Build-All.cmd --starter --package-only", PACKAGER)

    def test_documentation_describes_real_argument_conflicts(self):
        self.assertIn("if \"%PACKAGE%\"==\"1\" if \"%PACKAGE_ONLY%\"==\"1\" goto invalid_args", BUILD_ALL)
        self.assertIn("if \"%PACKAGE_ONLY%\"==\"1\" if defined FULL_ARGS goto invalid_args", BUILD_ALL)
        self.assertIn("--package` and `--package-only` cannot be used together", REFERENCE)


if __name__ == "__main__":
    unittest.main()
