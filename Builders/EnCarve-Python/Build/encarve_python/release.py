from __future__ import annotations

import json
import logging
import os
import re
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


USER_AGENT = "EnCarve-Python-Builder/0.2"
DEFAULT_CACHE_TTL_HOURS = 24
LOGGER = logging.getLogger(__name__)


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


def _read_cache(path, url: str, ttl_seconds: int):
    """Return (payload, is_fresh) for a URL-bound cache entry; reject malformed entries."""
    try:
        entry = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(entry, dict) or entry.get("schema_version") != 1 or entry.get("url") != url:
            return None, False
        fetched_at = float(entry["fetched_at"])
        payload = entry["payload"]
        age = max(0.0, time.time() - fetched_at)
        return payload, age <= ttl_seconds
    except (OSError, ValueError, TypeError, KeyError, json.JSONDecodeError):
        return None, False


def _write_cache(path, url: str, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    entry = {"schema_version": 1, "url": url, "fetched_at": time.time(), "payload": payload}
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(entry, stream, ensure_ascii=False, separators=(",", ":"))
            stream.write("\n")
        os.replace(temporary, path)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def _is_rate_limited(exc: urllib.error.HTTPError) -> bool:
    return exc.code in (403, 429)


def _cached_url_payload(url: str, path, ttl_seconds: int, *, expect_type):
    cached, fresh = _read_cache(path, url, ttl_seconds)
    if fresh and isinstance(cached, expect_type):
        LOGGER.info("Using cached WinPython metadata: %s", path.name)
        return cached
    try:
        payload = _get_bytes(url)
        if expect_type is str:
            value = payload.decode("utf-8", errors="replace")
        else:
            value = json.loads(payload.decode("utf-8"))
        if not isinstance(value, expect_type):
            raise RuntimeError(f"Unexpected response type while retrieving {url}")
        _write_cache(path, url, value)
        LOGGER.info("Updated WinPython metadata cache: %s", path.name)
        return value
    except urllib.error.HTTPError as exc:
        if not _is_rate_limited(exc):
            raise
        if cached is None or not isinstance(cached, expect_type):
            raise RuntimeError(
                f"WinPython metadata request was rate-limited (HTTP {exc.code}) and no usable cache exists: {url}"
            ) from exc
        LOGGER.warning(
            "WinPython metadata request rate-limited (HTTP %s); using stale cached %s metadata",
            exc.code, path.name,
        )
        return cached


def discover_latest(
    api_url: str,
    python_version: tuple[int, int, int],
    variant: str,
    checksum_inventory_url: str | None = None,
    cache_dir=None,
    cache_ttl_hours: int = DEFAULT_CACHE_TTL_HOURS,
) -> WinPythonRelease:
    """Select WinPython using cached release/checksum metadata and fail-closed SHA-256 lookup."""
    variant = variant.lower()
    if variant not in {"dot", "slim"}:
        raise ValueError(f"Unsupported WinPython variant: {variant!r}")

    requested = tuple(python_version)
    if len(requested) != 3:
        raise ValueError(f"Expected a three-part Python version, got {requested!r}")
    if cache_ttl_hours < 0:
        raise ValueError("cache_ttl_hours must be non-negative")

    if cache_dir is None:
        # Backward-compatible behavior for callers that do not configure a cache.
        payload = json.loads(_get_bytes(api_url).decode("utf-8"))
    else:
        from pathlib import Path
        cache_root = Path(cache_dir)
        ttl_seconds = int(cache_ttl_hours * 3600)
        payload = _cached_url_payload(
            api_url, cache_root / "winpython-releases.json", ttl_seconds, expect_type=list
        )
    if not isinstance(payload, list):
        raise RuntimeError("WinPython releases API returned an unexpected response")

    candidates = []
    for release in payload:
        if not isinstance(release, dict) or release.get("draft") or release.get("prerelease"):
            continue
        for asset in release.get("assets") or []:
            if not isinstance(asset, dict):
                continue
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
    if cache_dir is None:
        inventory = _get_bytes(inventory_url).decode("utf-8", errors="replace")
    else:
        inventory = _cached_url_payload(
            inventory_url, cache_root / "winpython-checksum-inventory.json",
            ttl_seconds, expect_type=str,
        )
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
