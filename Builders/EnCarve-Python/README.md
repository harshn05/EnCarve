# EnCarve-Python Builder

Build-time tooling for the `EnCarve-Python` runtime module. The builder runs under the shared builder-host CPython runtime at `Builders/EnCarve-Base/Build/runtime`; its `Build.cmd` automatically bootstraps that runtime when missing or invalid. A fresh checkout does not require a system Python installation. This host interpreter is used only to run the builder and is not the Python version installed in the EnCarve-Python runtime module.

The builder resolves the target Python version from the current MSYS2 UCRT64 repository package and selects a compatible stable WinPython distribution. The builder-host CPython version and the EnCarve-Python target version are deliberately independent.

## Commands

Run from the repository root:

```bat
Builders\EnCarve-Python\Build\Build.cmd plan
Builders\EnCarve-Python\Build\Build.cmd plan --full
Builders\EnCarve-Python\Build\Build.cmd build
Builders\EnCarve-Python\Build\Build.cmd build --full
Builders\EnCarve-Python\Build\Build.cmd validate
Builders\EnCarve-Python\Build\Build.cmd clean
```

- Default `build` is **minimal**: matching WinPython `dot` archive, upgrade pip, install no additional pip packages.
- `build --full` selects the matching WinPython `slim` archive, upgrades pip, and installs every package in `Build/config/packages.toml`.
- `plan` performs live MSYS2 and WinPython release discovery without downloading the archive.
- `validate` validates the newest completed staged build using its recorded mode and exact Python version.
- `clean` removes abandoned temporary build artifacts while preserving completed staging builds, verified downloads, logs, status history and explicitly retained work directories.

Use `--output-root D:\EnCarve-Build` to select a different output location, or `--keep-work` to retain extracted archive contents for diagnosis.

## Version and asset discovery

The builder reads the current package version for `mingw-w64-ucrt-x86_64-python` from the official MSYS2 UCRT64 package page. The MSYS2 package release suffix (for example, `-4`) is not part of the Python version.

It then queries the official WinPython GitHub releases API. Selection follows this policy:

1. Prefer a stable WinPython release with an exact Python major/minor/micro match.
2. If the exact patch is unavailable, select the newest stable patch in the same major.minor series.
3. Never cross a Python major or minor version boundary. Drafts, prereleases, free-threaded variants, mismatched major/minor versions, and unsupported archive formats are excluded.

- Minimal: `WinPython64-<version>dot.zip`
- Full: `WinPython64-<version>slim.7z`

The SHA-256 is read from WinPython's official checksum inventory and verified after download. If MSYS2's version cannot be read, or no compatible stable WinPython variant/checksum is available within the same major.minor series, the build fails rather than silently crossing a compatibility boundary.

No Python patch version, WinPython release, URL or checksum is pinned in configuration. The manifest records the requested MSYS2 package version, selected WinPython version, whether selection was exact or a same-minor fallback, variant, asset URL and checksum in `EnCarve-Python/Build-Manifest.json`.

## Runtime contents and packages

The builder preserves the selected WinPython distribution's files and normalizes the interpreter directory to `python/`, matching the existing EnCarve-Base launcher expectation.

The full package list remains in `Build/config/packages.toml`:

- `mayavi`
- `art`
- `pyvista`
- `mkdocs-material`
- `pyside6`
- `pyinstaller`
- `pytz`

Packages are installed using the staged WinPython interpreter, never the MSYS2 Python interpreter. Minimal mode does not install any of these packages.

## Output and lifecycle

```text
Build-Output/
├── Build-Status/
├── Downloads/WinPython/
├── Locks/
├── Logs/
├── Staging/
└── Work/WinPython/
```

Each build uses a unique UTC build ID and a hidden `.EnCarve-Python-<build_id>.building` candidate. The candidate is validated before atomic publication to `Staging/EnCarve-Python-<build_id>`. Canonical build status and manifest records identify the build mode and actual package installation list.

## Tests

Run from the repository root:

```bat
set "PYTHONPATH=%CD%\Builders\EnCarve-Python\Build;%PYTHONPATH%"
python -m unittest discover -s Builders\EnCarve-Python\Build\tests -v
```

Tests cover MSYS2 version parsing, WinPython asset selection/checksum parsing, and build lifecycle behavior. Lifecycle tests mock network access, downloads, extraction and pip operations.


## WinPython release metadata cache

The builder stores WinPython release metadata and the official checksum inventory under `Build-Output/Cache/WinPython`. Entries are URL-bound and written atomically. Fresh entries are reused for 24 hours by default; configure `discovery.cache_ttl_hours` in `Build/config/runtime.toml` to change the freshness window.

If GitHub or the checksum host responds with HTTP 403 or 429, the builder may use an existing cached response even when it is stale. It fails with a clear error if no valid cache is available. This cache contains discovery metadata only. Downloaded WinPython archives continue to be checked against the selected official SHA-256 value, and missing or invalid checksum entries remain fatal.

Run the Python builder tests from the repository root with `Builders\EnCarve-Python\Build\Run-Tests.cmd`. The CMD entry point invokes PowerShell, which runs the suite with EnCarve's shared embedded CPython.
