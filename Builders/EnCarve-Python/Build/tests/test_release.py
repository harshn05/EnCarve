from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from encarve_python.release import _parse_version, _sha256_from_inventory, discover_latest


class ReleaseParsingTests(unittest.TestCase):
    def _payload(self, filenames):
        return [{
            "tag_name": "release", "name": "WinPython release",
            "draft": False, "prerelease": False,
            "published_at": "2026-12-13T00:00:00Z",
            "html_url": "https://example.invalid/release",
            "assets": [
                {"name": name, "browser_download_url": f"https://example.invalid/{name}"}
                for name in filenames
            ],
        }]

    def _discover(self, payload, wanted, variant="dot"):
        filenames = [a["name"] for r in payload for a in r["assets"]]
        inventory = "MD5 | SHA-1 | SHA-256 | Binary\n" + "\n".join(
            f"abc | def | {'a' * 64} | {name}" for name in filenames
        )
        with patch("encarve_python.release._get_bytes", side_effect=[
            json.dumps(payload).encode(), inventory.encode()
        ]):
            return discover_latest("https://example.invalid/api", wanted, variant)

    def test_standard_dot_zip_archive(self):
        self.assertEqual(_parse_version("WinPython64-3.14.10.0dot.zip"),
                         ((3, 14, 10), "3.14.10.0", "dot", 0, "zip"))

    def test_standard_slim_archive(self):
        self.assertEqual(_parse_version("WinPython64-3.14.10.0slim.7z"),
                         ((3, 14, 10), "3.14.10.0", "slim", 0, "7z"))

    def test_supports_post_revision(self):
        self.assertEqual(_parse_version("WinPython64-3.14.10.0slim_post1.7z"),
                         ((3, 14, 10), "3.14.10.0", "slim", 1, "7z"))

    def test_excludes_free_threaded_and_wrong_formats(self):
        for name in ("WinPython64-3.14.10.0slimf.7z", "WinPython64-3.14.10.0dotf.zip",
                     "WinPython64-3.14.10.0slim.zip", "WinPython64-3.14.10.0dot.7z",
                     "WinPython64-3.14.10.0slim.exe"):
            self.assertIsNone(_parse_version(name))

    def test_exact_patch_is_preferred_over_newer_patch_fallback(self):
        payload = self._payload(["WinPython64-3.14.10.0dot.zip", "WinPython64-3.14.11.0dot.zip"])
        release = self._discover(payload, (3, 14, 10))
        self.assertEqual(release.python_version, (3, 14, 10))
        self.assertEqual(release.version_match, "exact")

    def test_newest_stable_same_minor_patch_is_fallback(self):
        payload = self._payload([
            "WinPython64-3.14.9.0dot.zip", "WinPython64-3.14.10.0dot.zip",
            "WinPython64-3.14.10.0dot_post1.zip", "WinPython64-3.13.18.0dot.zip",
            "WinPython64-3.15.2.0dot.zip",
        ])
        release = self._discover(payload, (3, 14, 11))
        self.assertEqual(release.archive_name, "WinPython64-3.14.10.0dot_post1.zip")
        self.assertEqual(release.python_version, (3, 14, 10))
        self.assertEqual(release.requested_python_version, (3, 14, 11))
        self.assertEqual(release.version_match, "same-minor-fallback")

    def test_never_falls_back_across_minor_series(self):
        payload = self._payload(["WinPython64-3.13.18.0dot.zip", "WinPython64-3.15.2.0dot.zip"])
        with self.assertRaisesRegex(RuntimeError, "same 3.14 minor series"):
            self._discover(payload, (3, 14, 11))

    def test_full_variant_uses_slim_only(self):
        payload = self._payload(["WinPython64-3.14.10.0dot.zip", "WinPython64-3.14.9.0slim.7z"])
        release = self._discover(payload, (3, 14, 11), "slim")
        self.assertEqual(release.variant, "slim")
        self.assertEqual(release.python_version, (3, 14, 9))

    def test_reads_official_inventory_sha256(self):
        filename = "WinPython64-3.14.10.0slim_post1.7z"
        digest = "99df4d8f58db2fdcda3e629cba5d1550207b396a27c74b78bd96b753530bb217"
        inventory = ("MD5 | SHA-1 | SHA-256 | Binary | Size | blake2b-256\n"
                     f"abc | def | {digest} | {filename} | 100 Bytes | ghi\n")
        self.assertEqual(_sha256_from_inventory(inventory, filename), digest)

    def test_missing_hash_fails_closed(self):
        with self.assertRaises(ValueError):
            _sha256_from_inventory("no matching entry", "missing.7z")


if __name__ == "__main__":
    unittest.main()
