# EnCarve-Base Builder

The **EnCarve-Base Builder** builds and maintains the [EnCarve-Base runtime module](../../EnCarve-Base). It provides Minimal and Full build modes and produces a validated, staged module without modifying the existing source directory.

This page is the user guide for selecting a build mode, checking prerequisites, running the builder, and locating its output. Internal pipeline behaviour is covered in the [Build Implementation Reference](Build/README.md).

## Build Modes

The builder supports two modes:

| Mode | Command | Package selection |
|---|---|---|
| **Minimal** | `Build.cmd build` | Packages with both `enabled = true` and `required = true` |
| **Full** | `Build.cmd build --full` | All packages with `enabled = true` |

Minimal is the default. Full is opt-in.

Package selection is controlled by `Build/config/packages.toml`. A package can be enabled without being selected in Minimal mode; such packages are included by `--full`.

The Minimal inventory currently contains 17 required package entries. These provide the core terminal and shell setup plus selected MSYS2 utilities. Full mode adds the configured optional development tools, editors, and command-line utilities. The exact inventory is maintained in `packages.toml`, which is the authoritative configuration.

## Requirements

- Windows x64.
- Internet connectivity for package resolution and downloads.
- The shared builder-host CPython 3.14.11 runtime under `Build/runtime`. The normal Base builder wrapper bootstraps it when missing or invalid. The other four module builders use this same bootstrap automatically, so a fresh checkout does not require a system Python installation. This runtime is build-time infrastructure and is not copied into the EnCarve-Base runtime module.
- `curl.exe`, `certutil.exe`, and `%SystemRoot%\\System32\\tar.exe` for the first-run CPython bootstrap.
- WinGet for packages configured to use WinGet.
- Windows Installer (`msiexec`) for MSI-based package extraction.
- **7-Zip for both Minimal and Full builds.** Minimal includes required MSYS2 utility packages whose `.pkg.tar.zst` archives are extracted with 7-Zip. Provide `7z.exe` in `EnCarve-Base/_Tools/` or on `PATH` before starting the build. Full mode can also install the configured portable 7-Zip package for subsequent use.

The builder uses Python's standard library. It does not depend on WinPython, MSYS2 Python, pip, or third-party Python packages.

Some requirements apply only to selected packages and installation methods.

## Usage

Run commands from the repository root.

### Show the Minimal package plan

```bat
Builders\EnCarve-Base\Build\Build.cmd plan
```

### Show the Full package plan

```bat
Builders\EnCarve-Base\Build\Build.cmd plan --full
```

### Build EnCarve-Base in Minimal mode

```bat
Builders\EnCarve-Base\Build\Build.cmd build
```

### Build EnCarve-Base in Full mode

```bat
Builders\EnCarve-Base\Build\Build.cmd build --full
```

Full mode includes all enabled packages, including optional packages, and applies the configured frozen Visual Studio Code extension workflow.

### Increase download concurrency

```bat
Builders\EnCarve-Base\Build\Build.cmd build --jobs 6
```

The default download concurrency is four jobs.

### Use a custom output directory

```bat
Builders\EnCarve-Base\Build\Build.cmd build --output-root "D:\EnCarve-Build-Output"
```

By default, generated build data is stored in `Build-Output` at the repository root. `--output-root` selects another location for downloads, caches, logs, staging candidates, locks, and build-status history.

### Preserve failed staging work

```bat
Builders\EnCarve-Base\Build\Build.cmd build --keep-work
```

By default, an incomplete staging candidate is removed after a failed or cancelled build. `--keep-work` preserves it for diagnostic inspection.

### Treat optional package failures as build failures

```bat
Builders\EnCarve-Base\Build\Build.cmd build ^
  --repo-root "%CD%" ^
  --full --include-optional
```

In Full mode, optional package failures are normally recorded in the manifest without failing the complete build. `--include-optional` makes those failures affect the build exit status.

### Validate the existing Base module

```bat
Builders\EnCarve-Base\Build\Build.cmd validate
```

### Freeze Visual Studio Code extensions

```bat
Builders\EnCarve-Base\Build\Build.cmd freeze-vscode
```

This explicit maintenance operation resolves compatible extension versions, downloads their VSIX packages, and updates the frozen extension lock metadata. Use it when you deliberately want to refresh the frozen extension versions.

## Build Output

Generated files are stored under `Build-Output` at the repository root by default:

```text
Build-Output/
├── Build-Status/  # Per-build status history
├── Cache/         # Persistent caches, including VS Code Marketplace data
├── Downloads/     # Persistent package download cache
├── Locks/         # Module-scoped build and cleanup locks
├── Logs/          # Build logs
├── Staging/       # Timestamped completed modules and incomplete candidates
└── Work/          # Temporary extraction and installation files
```

A successful build produces a staged module under:

```text
Build-Output/
└── Staging/
    └── EnCarve-Base-<build-id>/
        └── EnCarve-Base/
            ├── Build-Manifest.json
            └── ThirdPartyNotices/
```

Review the build log and `Build-Manifest.json` before local deployment or optional local packaging of the staged module. The original `EnCarve-Base` directory remains untouched.

## Further Documentation

- [EnCarve-Base runtime module](../../EnCarve-Base/README.md): current runtime contents, directory organization, terminals, utilities, and environment loaders.
- [EnCarve-Base Evolution](../../EnCarve-Base/Evolution.md): historical background and development of the Base environment.
- [Build Implementation Reference](Build/README.md): bootstrap details, build stages, package configuration, VS Code extension handling, validation, staging finalization, failure behaviour, and implementation-specific testing.
