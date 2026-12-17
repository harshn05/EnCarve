from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def write_manifest(module_root: Path, build_id: str, msys2_package,
                   release, download_status: str, build_mode: str,
                   packages: list[str], pip_version: str) -> Path:
    msys2_version = tuple(msys2_package.python_version)
    winpython_version = tuple(release.python_version)
    exact_match = winpython_version == msys2_version
    same_minor_fallback = (
        winpython_version[:2] == msys2_version[:2]
        and winpython_version[2] < msys2_version[2]
    )
    if not (exact_match or same_minor_fallback):
        raise ValueError(
            "Refusing to write a manifest for incompatible Python versions: "
            f"WinPython {'.'.join(map(str, winpython_version))}, "
            f"MSYS2 {'.'.join(map(str, msys2_version))}"
        )

    data = {
        "schema_version": 1,
        "module": "EnCarve-Python",
        "product": "EnCarve-Python",
        "build_id": build_id,
        "build_status": "completed",
        "build_time_utc": datetime.now(timezone.utc).isoformat(),
        "runtime": {
            "distribution": "WinPython",
            "release_name": release.name,
            "release_tag": release.tag,
            "release_url": release.release_url,
            "published_at": release.published_at,
            "winpython_version": release.version,
            "python_version": ".".join(map(str, winpython_version)),
            "msys2_package_name": msys2_package.name,
            "msys2_package_version": msys2_package.package_version,
            "msys2_python_version": ".".join(map(str, msys2_version)),
            "python_version_match": "exact" if exact_match else "same-minor-fallback",
            "variant": release.variant,
            "archive_name": release.archive_name,
            "archive_url": release.archive_url,
            "archive_sha256": release.sha256,
            "download_status": download_status,
        },
        "build_mode": build_mode,
        "pip_version": pip_version,
        "installed_packages": packages,
        "builder": "Python standard library",
    }
    path = module_root / "Build-Manifest.json"
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temporary.replace(path)
    return path
