from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.docs.prepare_pdf_content import (
    PACKAGE_COMMAND,
    _find_package_command_block,
    prepare_documentation,
)


class PreparePdfContentTests(unittest.TestCase):
    def test_locates_current_numbered_package_install_step(self):
        markdown = """# MSYS2

4. **Install the required packages.** This section contains the package command.

    ```bash
    pacman -S old-package
    ```

5. **Remove unnecessary packages.**
"""
        match = _find_package_command_block(markdown)
        self.assertEqual(match.body.strip(), "pacman -S old-package")

    def test_does_not_depend_on_obsolete_heading_text(self):
        markdown = """4. **Install the required packages.**

    ```bash
    pacman -S old-package
    ```

"""
        self.assertNotIn("Install these packages", markdown)
        self.assertEqual(
            _find_package_command_block(markdown).body.strip(),
            "pacman -S old-package",
        )

    def test_fails_clearly_when_step_has_no_bash_command(self):
        markdown = """4. **Install the required packages.**

    The command is missing.

5. **Remove unnecessary packages.**
"""
        with self.assertRaisesRegex(ValueError, "within the MSYS2 package-install step"):
            _find_package_command_block(markdown)

    def test_rewrites_only_package_command_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            docs = Path(temp)
            msys2 = docs / "EnCarve-MSYS2"
            msys2.mkdir()
            readme = msys2 / "README.md"
            original = """# EnCarve-MSYS2

4. **Install the required packages.** Historical command.

    ```bash
    pacman -S old-package
    ```

5. **Remove large and unnecessary packages.**

    ```bash
    pacman -R old-package
    ```
"""
            readme.write_text(original, encoding="utf-8")
            self.assertTrue(prepare_documentation(docs))
            updated = readme.read_text(encoding="utf-8")
            self.assertIn(PACKAGE_COMMAND.strip(), updated)
            self.assertIn("pacman -R old-package", updated)
            self.assertFalse(prepare_documentation(docs))


if __name__ == "__main__":
    unittest.main()
