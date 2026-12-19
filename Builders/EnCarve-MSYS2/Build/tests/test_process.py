from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

BUILD = Path(__file__).resolve().parents[1]
if str(BUILD) not in sys.path:
    sys.path.insert(0, str(BUILD))

from encarve_msys2 import process


class Logger:
    def __init__(self):
        self.infos = []
        self.warnings = []

    def info(self, message, *args):
        self.infos.append(message % args if args else message)

    def warning(self, message, *args):
        self.warnings.append(message % args if args else message)


class PacmanBootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        bash = self.root / "usr" / "bin" / "bash.exe"
        bash.parent.mkdir(parents=True)
        bash.write_bytes(b"")
        self.logger = Logger()

    def tearDown(self):
        self.temporary.cleanup()

    @mock.patch("encarve_msys2.process.subprocess.run")
    def test_keyring_initialization_uses_configured_gpgdir_and_populates_official_keyring(self, run):
        run.return_value = mock.Mock(returncode=0)
        process.initialize_keyring(self.root, self.logger)

        command = run.call_args.args[0]
        self.assertEqual(command[0], str(self.root / "usr" / "bin" / "bash.exe"))
        shell_script = command[-1]
        self.assertIn('pacman-conf.exe gpgdir', shell_script)
        self.assertIn('export GNUPGHOME=', shell_script)
        self.assertIn('pacman-key --init', shell_script)
        self.assertIn('pacman-key --populate msys2', shell_script)
        self.assertIn('test -w "$GNUPGHOME"', shell_script)
        self.assertFalse(run.call_args.kwargs.get("check", False))

    @mock.patch("encarve_msys2.process.subprocess.run")
    def test_keyring_initialization_failure_is_fatal(self, run):
        run.return_value = mock.Mock(returncode=1)
        with self.assertRaisesRegex(RuntimeError, "MSYS2 command failed"):
            process.initialize_keyring(self.root, self.logger)

    @mock.patch("encarve_msys2.process.run_msys_command")
    def test_update_retries_first_pass_from_fresh_shell_and_requires_second_pass_success(self, run):
        run.side_effect = [17, 0, 0]
        process.update_system(self.root, self.logger)

        self.assertEqual(run.call_count, 3)
        self.assertEqual(run.call_args_list[0].args[1], "pacman --noconfirm -Syuu")
        self.assertTrue(run.call_args_list[0].kwargs["allow_failure"])
        self.assertEqual(run.call_args_list[1].args[1], "pacman --noconfirm -Syuu")
        self.assertFalse(run.call_args_list[1].kwargs.get("allow_failure", False))
        self.assertEqual(run.call_args_list[2].args[1], "pacman -Q pacman")
        self.assertTrue(any("pass 1 exited with status 17" in item for item in self.logger.warnings))

    @mock.patch("encarve_msys2.process.run_msys_command")
    def test_second_update_pass_failure_is_fatal(self, run):
        run.side_effect = [0, RuntimeError("repository signature verification failed")]
        with self.assertRaisesRegex(RuntimeError, "signature verification failed"):
            process.update_system(self.root, self.logger)
        self.assertEqual(run.call_count, 2)

    @mock.patch("encarve_msys2.process.run_msys_command")
    def test_first_update_failure_followed_by_second_failure_is_fatal(self, run):
        run.side_effect = [17, RuntimeError("database synchronization failed")]
        with self.assertRaisesRegex(RuntimeError, "database synchronization failed"):
            process.update_system(self.root, self.logger)
        self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
