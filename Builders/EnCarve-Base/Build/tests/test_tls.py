from __future__ import annotations

import ast
import ssl
import unittest
from pathlib import Path

from encarve_build import tls
from encarve_build._vendor import truststore


class NativeTlsTests(unittest.TestCase):
    def test_truststore_is_pinned_and_vendored(self):
        self.assertEqual(truststore.__version__, "0.10.4")
        package_dir = Path(truststore.__file__).resolve().parent
        self.assertTrue((package_dir / "LICENSE").is_file())
        self.assertTrue((package_dir / "_windows.py").is_file())

    def test_builder_initializes_tls_before_importing_networking_cli(self):
        build_script = Path(__file__).resolve().parents[1] / "build.py"
        tree = ast.parse(build_script.read_text(encoding="utf-8"))
        calls = [
            node.lineno for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "initialize_tls"
        ]
        cli_imports = [
            node.lineno for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
            and node.module == "encarve_build.cli"
        ]
        self.assertEqual(len(calls), 1)
        self.assertEqual(len(cli_imports), 1)
        self.assertLess(calls[0], cli_imports[0])

    def test_initialize_tls_is_idempotent_and_keeps_verification_enabled(self):
        tls._initialized = False
        tls.initialize_tls()
        tls.initialize_tls()

        self.assertTrue(tls._initialized)
        self.assertIs(ssl.SSLContext, truststore.SSLContext)

        context = ssl.create_default_context()
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)


if __name__ == "__main__":
    unittest.main()
