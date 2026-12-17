from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from encarve_python.validator import validate


class PythonVersionCompatibilityTests(unittest.TestCase):
    def _layout(self, root: Path):
        (root / "python").mkdir()
        (root / "scripts").mkdir()
        (root / "python" / "python.exe").touch()
        (root / "scripts" / "env.bat").touch()

    def _validate_version(self, actual: str, expected=(3, 14, 11)):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self._layout(root)
            with patch("encarve_python.validator.subprocess.check_output", return_value=actual):
                return validate(root, expected, "minimal")

    def test_accepts_exact_version(self):
        result = self._validate_version("3.14.11")
        self.assertEqual(result["version_match"], "exact")

    def test_accepts_older_patch_in_same_minor_series(self):
        result = self._validate_version("3.14.10")
        self.assertEqual(result["version_match"], "same-minor-fallback")

    def test_rejects_newer_patch_than_requested(self):
        with self.assertRaisesRegex(RuntimeError, "only an exact match"):
            self._validate_version("3.14.12")

    def test_rejects_different_minor_series(self):
        with self.assertRaisesRegex(RuntimeError, "only an exact match"):
            self._validate_version("3.13.18")


if __name__ == "__main__":
    unittest.main()
