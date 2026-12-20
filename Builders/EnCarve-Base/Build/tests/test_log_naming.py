from __future__ import annotations

import sys
import unittest
from pathlib import Path

BUILD = Path(__file__).resolve().parents[1]
if str(BUILD) not in sys.path:
    sys.path.insert(0, str(BUILD))

from encarve_build.cli import build_log_path


class BaseBuildLogNamingTests(unittest.TestCase):
    def test_log_filename_uses_module_and_exact_build_id(self):
        output_root = Path("C:/EnCarve/Build-Output")
        build_id = "20261220-175925-711834"

        result = build_log_path(output_root, build_id)

        self.assertEqual(
            result,
            output_root / "Logs" / "EnCarve-Base-20261220-175925-711834.log",
        )


if __name__ == "__main__":
    unittest.main()
