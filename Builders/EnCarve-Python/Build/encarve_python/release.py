from __future__ import annotations

import json
import re
import urllib.request
from dataclasses import dataclass


USER_AGENT = "EnCarve-Python-Builder/0.2"


@dataclass(frozen=True)
class WinPythonRelease:
    tag: str
    name: str
    version: str
    python_version: tuple[int, int, int]
    variant: str
    archive_name: str
    archive_format: str
    archive_url: str
    sha256: str
    published_at: str
    release_url: str
    requested_python_version: tuple[int, int, int]
    version_match: str


def _get_bytes(url: str, timeout: int = 45) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def _parse_version(filename: str):
    match = re.fullmatch(
        r"WinPython64-(\d+)\.(\d+)\.(\d+)\.(\d+)(dot|slim)(?:_post(\d+))?\.(zip|7z)",
        filename,
        re.I,
    )
    if not match:
        return None
    major, minor, patch, build = map(int, match.groups()[:4])
    variant = match.group(5).lower()
    post_revision = int(match.group(6) or 0)
    archive_format = match.group(7).lower()
    expected_format = "zip" if variant == "dot" else "7z"
    if archive_format != expected_format:
        return None
    return (major, minor, patch), f"{major}.{minor}.{patch}.{build}", variant, post_revision, archive_format


def _sha256_from_inventory(text: str, filename: str) -> str:
    for line in text.splitlines():
        if filename not in line:
            continue
        columns = [part.strip().strip("`*") for part in line.strip().strip("|").split("|")]
        if len(columns) >= 4:
            digest = columns[2].replace(" ", "")
            if re.fullmatch(r"[0-9a-fA-F]{64}", digest):
                return digest.lower()
        match = re.search(r"\b([0-9a-fA-F]{64})\s+" + re.escape(filename) + r"\b", line)
        if match:
            return match.group(1).lower()
    raise ValueError(f"Official SHA-256 entry not found for {filename}")


def discover_latest(
    api_url: str,
    python_version: tuple[int, int, int],
    variant: str,
    checksum_inventory_url: str | None = None,
) -> WinPythonRelease:
    """Prefer an exact Python patch; otherwise use the newest stable patch in the same minor line."""
    variant = variant.lower()
    if variant not in {"dot", "slim"}:
        raise ValueError(f"Unsupported WinPython variant: {variant!r}")

    requested = tuple(python_version)
    if len(requested) != 3:
        raise ValueError(f"Expected a three-part Python version, got {requested!r}")

    payload = json.loads(_get_bytes(api_url).decode("utf-8"))
    if not isinstance(payload, list):
        raise RuntimeError("WinPython releases API returned an unexpected response")

    candidates = []
    for release in payload:
        if release.get("draft") or release.get("prerelease"):
            continue
        for asset in release.get("assets") or []:
            filename = str(asset.get("name", ""))
            parsed = _parse_version(filename)
            if not parsed:
                continue
            py_version, full_version, asset_variant, post_revision, archive_format = parsed
            if py_version[:2] != requested[:2] or asset_variant != variant:
                continue
            candidates.append((full_version, post_revision, py_version, release, asset, archive_format))

    if not candidates:
        wanted = ".".join(map(str, requested))
        raise RuntimeError(
            f"No stable WinPython x64 {variant} archive for Python {wanted} or any patch in "
            f"the same {requested[0]}.{requested[1]} minor series was found"
        )

    exact = [item for item in candidates if item[2] == requested]
    match_policy = "exact" if exact else "same-minor-fallback"
    pool = exact or candidates
    _, _, selected_python_version, release, archive, archive_format = max(
        pool, key=lambda item: (item[2], item[0], item[1])
    )
    inventory_url = checksum_inventory_url or (
        "https://raw.githubusercontent.com/winpython/winpython.github.io/master/md5_sha1.txt"
    )
    inventory = _get_bytes(inventory_url).decode("utf-8", errors="replace")
    digest = _sha256_from_inventory(inventory, archive["name"])
    parsed = _parse_version(archive["name"])
    return WinPythonRelease(
        tag=str(release.get("tag_name", "")),
        name=str(release.get("name") or release.get("tag_name") or "WinPython"),
        version=parsed[1],
        python_version=selected_python_version,
        variant=variant,
        archive_name=archive["name"],
        archive_format=archive_format,
        archive_url=str(archive["browser_download_url"]),
        sha256=digest,
        published_at=str(release.get("published_at", "")),
        release_url=str(release.get("html_url", "")),
        requested_python_version=requested,
        version_match=match_policy,
    )
