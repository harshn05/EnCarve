from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
BUILD_ALL = (ROOT / "Build-All.cmd").read_text(encoding="utf-8")
SELECTION = (ROOT / "Packager" / "Invoke-BuildAllSelection.ps1").read_text(encoding="utf-8")


class BuildAllContractTests(unittest.TestCase):
    def test_base_is_mandatory(self):
        self.assertIn('Builders\\EnCarve-Base\\Build\\Build.cmd', BUILD_ALL)
        self.assertIn('Required EnCarve-Base builder is missing', BUILD_ALL)

    def test_general_optional_modules_are_skipped_when_builder_missing(self):
        self.assertIn('[SKIPPED] %~1 builder is unavailable.', BUILD_ALL)
        self.assertIn(':BuildOptional', BUILD_ALL)

    def test_present_optional_builder_failure_is_fatal(self):
        self.assertIn('Available optional builder failed: %~1', BUILD_ALL)

    def test_starter_requires_msys2_and_python_builders(self):
        self.assertIn('Starter Pack requires the EnCarve-MSYS2 builder.', BUILD_ALL)
        self.assertIn('Starter Pack requires the EnCarve-Python builder.', BUILD_ALL)

    def test_starter_deployment_and_packaging_are_scoped(self):
        self.assertIn('-Starter -Deploy', BUILD_ALL)
        self.assertIn('-Starter -Package', BUILD_ALL)
        self.assertIn("$included = @('EnCarve-Base', 'EnCarve-MSYS2', 'EnCarve-Python')", SELECTION)
        self.assertIn("$excluded = @('EnCarve-ToolChains', 'EnCarve-DotNet')", SELECTION)

    def test_package_only_does_not_call_builders_or_deploy(self):
        package_only = BUILD_ALL.split(':package_only', 1)[1].split(':BuildOptional', 1)[0]
        self.assertNotIn('Build.cmd', package_only)
        self.assertNotIn('Deploy.cmd', package_only)
        self.assertIn('PACKAGE_ONLY', BUILD_ALL)

    def test_package_switch_is_opt_in(self):
        self.assertIn('if not "%PACKAGE%"=="1" goto success', BUILD_ALL)
        self.assertIn('python.exe', BUILD_ALL)

    def test_selection_helper_restores_hidden_staging_in_finally(self):
        self.assertIn('finally {', SELECTION)
        self.assertIn('Move-Item -LiteralPath $item.Hidden -Destination $item.Original', SELECTION)
        self.assertIn('$restoreItems = @($moved.ToArray())', SELECTION)
        self.assertIn('[array]::Reverse($restoreItems)', SELECTION)
        self.assertNotIn('Select-Object -Reverse', SELECTION)
        self.assertIn('No staged payload is deleted or modified.', SELECTION)


if __name__ == "__main__":
    unittest.main()
