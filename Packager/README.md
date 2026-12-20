# EnCarve Packager

The EnCarve Packager creates optional local ISO images from runtime modules produced by the EnCarve builders. It selects the latest available staged build for each module, creates an ISO image and a Zstandard-compressed archive, and writes the results to a local `release/` directory.

The Packager is independent of the root-level `Deploy.PS1` workflow. `Deploy.PS1` prepares a local, path-based EnCarve deployment; the Packager creates optional local image archives for testing, personal use, or archival. It is not a public runtime distribution or GitHub release publishing workflow.

## Overview

The local packaging workflow is:

1. Locate the latest staged build of each module under `Build-Output/Staging/`.
2. Require `EnCarve-Base`; process the other modules when their staged builds are available.
3. Package only the module payload directory, excluding staging-level metadata such as `Build-Status.json`.
4. Create an ISO and a `.iso.zst` archive for each available module.
5. Write the generated images to the local packaging output directory.
6. Generate SHA-256 checksums for the generated images.

## Repository layout

```text
EnCarve/
├── Build-Output/
│   └── Staging/
│       ├── EnCarve-Base-<timestamp>/
│       │   ├── EnCarve-Base/
│       │   └── Build-Status.json
│       ├── EnCarve-Python-<timestamp>/
│       │   └── EnCarve-Python/
│       └── ...
│
├── EnCarveLauncherBuilder/
│   └── EnCarve.exe
│
└── Packager/
    ├── bootstrap.py
    ├── mkisozst-oscdimg.cmd
    ├── mkisozst-oscdimg.ps1
    ├── checkgen.cmd
    ├── .tools/                  # downloaded local tools; Git-ignored
    ├── .encarve-manifests/      # incremental build metadata; Git-ignored
    └── release/                  # generated local images and checksums; Git-ignored
```

Each timestamped staging directory is a build wrapper. The module payload is the child directory whose name matches the module name. The wrapper itself is not used as the ISO source.

## Requirements

- Windows
- Python 3.10 or later
- WinGet, supplied by Microsoft App Installer, when OSCDIMG is not already available
- PowerShell
- Access to download the required tools when they are not already installed

The bootstrap prepares the external packaging tools automatically:

<div class="module-summary-table" markdown="1">

| Tool | How it is obtained | Local handling |
|---|---|---|
| OSCDIMG | Installed through WinGet using package ID `Microsoft.OSCDIMG` | Uses the installed executable; it is not copied into the repository |
| Zstandard CLI | Downloaded from the official `facebook/zstd` GitHub release | Extracted under `Packager/.tools/zstd/` |
</div>

If OSCDIMG is already discoverable in `PATH`, a Windows ADK Deployment Tools location, or a common WinGet package location, the bootstrap reuses it. If WinGet is unavailable or installation fails, the bootstrap stops with an error.

The Packager does not commit these third-party executables. Its `.tools/` directory is local and ignored by Git.

## Run the Packager

From the repository root, run:

```cmd
python Packager\bootstrap.py
```

The bootstrap checks for the required tools, installs or downloads anything missing, verifies that the executables can be found, and launches `mkisozst-oscdimg.ps1`.

The lower-level command wrapper can also be used when the tools are already available:

```cmd
Packager\mkisozst-oscdimg.cmd
```

The PowerShell script accepts executable paths from the bootstrap through the `ENCARVE_OSCDIMG` and `ENCARVE_ZSTD` environment variables. It retains a local `Packager/oscdimg.exe` and `Packager/zstd.exe` fallback for manual use.


## Using Build-All for repeat packaging

The repository-level [`Build-All.cmd --package-only`](../COMMAND-REFERENCE.md#package-only-operation) entry point packages existing staged module builds without invoking module builders or deployment. Use `Build-All.cmd --starter --package-only` to package only the existing EnCarve-Base, EnCarve-MSYS2, and EnCarve-Python staging set.

The Starter Pack selector temporarily removes EnCarve-ToolChains and EnCarve-DotNet staging directories from the Packager's discovery area, then restores those directories after packaging. The Packager still removes stale release archives and manifests for modules absent from the selected set. See the [Build-All Orchestrator reference](../COMMAND-REFERENCE.md#build-all-orchestrator) for the complete command matrix and behaviour.

!!! warning "Important: Starter Pack packaging cleanup"
    Starter Pack packaging includes only EnCarve-Base, EnCarve-MSYS2, and EnCarve-Python. The EnCarve-ToolChains and EnCarve-DotNet staging directories are restored after packaging, but their previously generated ISO and `.iso.zst` release archives and associated packaging manifests may be removed because these modules are excluded from the selected packaging set.

    This cleanup affects generated release artifacts, not the restored staging directories. Rebuild or repackage the omitted modules if you need those release archives again.

## Staged build selection

The Packager reads from:

```text
Build-Output/Staging/
```

For each module, it selects the lexicographically newest staging directory whose name begins with the module name followed by a hyphen. It does not validate the timestamp or inspect the staging build status.

```text
EnCarve-Base-<timestamp>/
EnCarve-MSYS2-<timestamp>/
EnCarve-Python-<timestamp>/
EnCarve-ToolChains-<timestamp>/
EnCarve-DotNet-<timestamp>/
```

The selected build must contain its corresponding payload directory, for example:

```text
Build-Output/Staging/
└── EnCarve-Base-20261203-205405-792824/
    ├── EnCarve-Base/       # ISO source
    └── Build-Status.json  # not packaged
```

### Required and optional modules

`EnCarve-Base` is mandatory. If no staged Base build or no `EnCarve-Base` payload directory is found, packaging stops with an error.

The other modules are optional:

- `EnCarve-MSYS2`
- `EnCarve-Python`
- `EnCarve-ToolChains`
- `EnCarve-DotNet`

When an optional module is absent, the script reports it as `SKIPPED` and does not create its ISO or `.iso.zst` archive. Any stale ISO/ZST pair and metadata manifest for that missing module are removed so the local `release/` directory does not accidentally retain artifacts from an older build.

## Local output

Generated files are written to the ignored local `release/` directory:

```text
Packager/release/
├── EnCarve-Base.iso
├── EnCarve-Base.iso.zst
├── EnCarve-Python.iso
├── EnCarve-Python.iso.zst
└── checksum.txt
```

The example shows a run where only Base and Python are available. The actual contents depend on the staged modules.

For each available module, the Packager:

1. Creates an ISO using OSCDIMG.
2. Compresses the ISO using Zstandard level 3.
3. Tests the compressed archive using `zstd -t`.
4. Retains the ISO and `.iso.zst` outputs locally only after the compressed archive passes the integrity test.

Both ISO and compressed outputs are retained in `release/`. The `.iso.zst` files are convenient compressed local images; they are not intended as EnCarve GitHub release assets.

### Launcher

The Packager copies the locally built launcher from:

```text
EnCarveLauncherBuilder/EnCarve.exe
```

to:

```text
Packager/release/EnCarve.exe
```

The launcher is refreshed on every packaging run, even when the module images are unchanged. The source executable must exist; otherwise, the packaging script stops with an explicit error. This copy is part of the local packaging output and is not uploaded or published by the Packager.

`EnCarve-Base` is the launcher entry point. When testing an image-based local layout, keep `EnCarve.exe` alongside the corresponding module images.

### SHA-256 checksums

At the end of the packaging run, the script automatically creates:

```text
Packager/release/checksum.txt
```

The file contains a SHA-256 hash for:

- Every module `.iso` file present in the local `release/` directory
- Every module `.iso.zst` file present in the local `release/` directory
- The launcher, if the packaging script has copied it there

Missing optional modules are simply absent from the checksum inventory. You do not need to run a separate checksum command after the normal bootstrap workflow.

The standalone `checkgen.cmd` helper is retained for manual checksum generation. It follows the legacy all-modules workflow and expects both ISO and `.iso.zst` files for all five modules to be present. For optional-module packaging, rely on the automatic checksum generation in `mkisozst-oscdimg.ps1`.

## Incremental packaging

The Packager maintains one metadata manifest per module in:

```text
Packager/.encarve-manifests/
```

It compares the selected module payload with the previous manifest and rebuilds only when a change is detected or an expected output is missing.

Change detection uses:

- Relative file path
- File size
- Last-write time in UTC

It does not calculate content hashes for source files. A change that leaves all three metadata values unchanged may not be detected.

The manifest is updated only after the ISO has been created, compressed, verified, and written successfully. A failed module build is therefore eligible for retry on the next run.

### Existing archives without a manifest

If a module has no manifest but both its ISO and `.iso.zst` files already exist in `release/`, the script creates a baseline manifest and retains the existing images, assuming they are current. It does not rebuild that module during that run.

To force a rebuild, remove that module's manifest from `.encarve-manifests/` and remove its existing ISO and `.iso.zst` files from `release/` before running the Packager.

## Local packaging checklist

Before relying on a local image set:

- [ ] Confirm that the intended staged `EnCarve-Base` build exists.
- [ ] Confirm that any optional modules needed for this local image set have staged builds.
- [ ] Run `python Packager\bootstrap.py` and confirm it completes without errors.
- [ ] Confirm that the expected ISO and `.iso.zst` files exist under `release/`.
- [ ] Confirm that each compressed archive passes the Zstandard integrity test.
- [ ] Confirm that `release/checksum.txt` was generated.
- [ ] Verify that the images and checksum file correspond to the same local packaging run.

These checks validate local packaging outputs. They are not a release-publishing checklist, and the generated files are not uploaded to GitHub Releases by the EnCarve project.

## Separation of responsibilities

- **Builders** create runtime module builds in `Build-Output/Staging/`.
- **Deploy** prepares a local path-based deployment by configuring references to staged modules.
- **Packager** creates optional local ISO and Zstandard images from staged module payloads and writes checksum information.

The Packager does not build runtime modules and does not modify the staging directories. It does not publish prebuilt runtime modules, create GitHub releases, or upload release assets.

Third-party components included in locally generated images remain subject to their respective upstream licenses, terms, and applicable redistribution requirements. Creating an image locally does not grant permission to redistribute its contents.
