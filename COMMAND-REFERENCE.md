# EnCarve Command Reference

This page is the command-oriented companion to the module guides. It records the command-line interfaces present in the repository, including the five builders, deployment, local packaging, tests, and documentation generation.

Commands are written for **CMD** and are shown relative to the **EnCarve repository root**, unless stated otherwise. Quote paths that contain spaces. Run `Build.cmd` commands from any working directory; the wrappers resolve the repository root from their own location. The examples below use the repository root to keep paths easy to identify.

> **Source of truth:** Builder arguments are defined by each module's `Build/build.py`; builder behaviour and output descriptions are cross-checked against the module's builder README. This reference describes the checked-in command interfaces, not hypothetical future options.

## Command conventions

### Builder command shape

```bat
Builders\<Module>\Build\Build.cmd [action] [options]
```

The action is optional and defaults to `build`. No builder requires an additional positional argument. Each builder has its own action and option set, so an option supported by one builder must not be assumed to work in another.

All five builder wrappers use the shared builder-host CPython runtime under `Builders\EnCarve-Base\Build\runtime`. The wrappers bootstrap the repository-managed CPython 3.14.11 runtime when it is missing or invalid. A fresh checkout therefore does not require a separately installed system Python just to run a builder. This host interpreter runs the build tools; it is not the Python runtime supplied by EnCarve-Python.

The first-run bootstrap needs internet access and Windows `curl.exe`, `certutil.exe`, and `%SystemRoot%\System32\tar.exe`. Build-specific requirements, such as 7-Zip or WinGet, are listed in the relevant builder guide.

### Shared builder options

Every builder accepts these two path options:

| Option | Required arguments | Purpose | Default / expected result |
|---|---|---|---|
| `--repo-root PATH` | A repository directory | Selects the EnCarve repository root used to locate source modules and shared files. | The repository root is inferred from the builder's location. |
| `--output-root PATH` | A writable output directory | Moves generated build data, staging, downloads, caches, logs, and status records under another root where supported by that builder. | `<repo-root>\Build-Output`. |

The path arguments are optional. Pass Windows paths in quotes when they contain spaces, for example `--output-root "D:\EnCarve Build Output"`.

### Common action meanings

| Action | Purpose | Expected result |
|---|---|---|
| `plan` | Shows the selected build mode, package or asset plan, or project/SDK selection. | A plan is printed. It does not run the full runtime build. Some builders may perform limited upstream metadata discovery; the .NET plan may retrieve the small configured project file. |
| `build` | Creates a new runtime candidate, validates it, and publishes a completed staging build. | A timestamped directory under `Build-Output\Staging\` containing the module payload and build metadata. |
| `validate` | Runs the builder-specific validation against its documented source, newest staged build, or explicitly selected module directory. | A success report or a non-zero exit on validation failure. See the builder-specific notes below because the validation target differs. |
| `clean` | Removes abandoned temporary work and incomplete build artifacts according to that builder's cleanup policy. | Abandoned temporary material is removed; completed staging builds and persistent downloads/caches are generally retained. The builder guide defines the exact policy. |

`--full` also has builder-specific meaning. It is documented separately for each module below.

## EnCarve-Base Builder

**Entry point**

```bat
Builders\EnCarve-Base\Build\Build.cmd [build|plan|validate|freeze-vscode] [options]
```

**Purpose:** Builds or maintains the shared Base runtime, including terminals, utilities, configuration, and environment-loader support. Minimal is the default package selection; Full includes all enabled package entries.

### Actions

| Command | Purpose | Expected result |
|---|---|---|
| `Build.cmd plan` | Lists the Minimal package selection. | Prints enabled, required packages selected for Minimal mode and skipped package entries. |
| `Build.cmd plan --full` | Lists the Full package selection. | Prints all enabled package entries selected for Full mode. |
| `Build.cmd build` | Builds Minimal EnCarve-Base. | Publishes `Build-Output\Staging\EnCarve-Base-<build-id>\EnCarve-Base`. |
| `Build.cmd build --full` | Builds Full EnCarve-Base, including enabled optional packages and the Full-mode VS Code extension workflow. | Publishes the validated Base module and its manifest/notices. |
| `Build.cmd validate` | Validates the repository's source `EnCarve-Base` directory. | Reports source-module validation success or failure. It does not select a staged build. |
| `Build.cmd freeze-vscode` | Resolves and freezes the VS Code extension set. | Updates the frozen extension lock metadata under `EnCarve-Base\_Tools\vscode\frozen-extensions` and uses the builder output cache. |

### Options

| Option | Required arguments | Purpose | Default / expected result |
|---|---|---|---|
| `--repo-root PATH` | Repository directory | Selects the repository root. | Inferred from the script location. |
| `--output-root PATH` | Output directory | Selects the build-output root. | `<repo-root>\Build-Output`. |
| `--jobs N` | Integer | Maximum number of concurrent package downloads. | `4`. |
| `--full` | None | Selects every enabled package, including optional packages. | Off; Minimal mode. |
| `--include-optional` | None | Makes optional package failures fail the build instead of only recording them in the manifest. | Off. Relevant when optional packages are selected, typically with `--full`. |
| `--keep-work` | None | Preserves a failed or cancelled staging candidate for diagnostics. | Off; failed/cancelled candidate is removed. |

**Important:** There is no `clean` action in the Base builder's current CLI. `freeze-vscode` is a maintenance action, not a build mode. The Base builder requires 7-Zip for both Minimal and Full builds to extract configured `.pkg.tar.zst` packages; see `Builders\EnCarve-Base\README.md` for the supported locations and other package-specific prerequisites.

## EnCarve-MSYS2 Builder

**Entry point**

```bat
Builders\EnCarve-MSYS2\Build\Build.cmd [build|plan|validate|clean] [options]
```

**Purpose:** Creates a fresh MSYS2 UCRT64 runtime in isolated work and staging directories.

### Actions

| Command | Purpose | Expected result |
|---|---|---|
| `Build.cmd plan` | Previews the Minimal MSYS2 build. | Prints the Minimal plan. |
| `Build.cmd plan --full` | Previews the configured package and integration workflow. | Prints the Full-mode plan. |
| `Build.cmd build` | Builds a fresh, initialized Minimal MSYS2 runtime. | Publishes `Build-Output\Staging\EnCarve-MSYS2-<build-id>\EnCarve-MSYS2`. Minimal skips configured package installation and the Full-only ITK/HDF5 and MINC2 integrations. |
| `Build.cmd build --full` | Builds the full configured MSYS2 development environment. | Publishes the runtime with configured package targets, ITK/HDF5 metadata patches, MINC2 runtime DLL correction, validation, manifest, and notices. |
| `Build.cmd validate` | Validates the repository's source `EnCarve-MSYS2` directory using Minimal requirements. | Reports source validation success or failure. |
| `Build.cmd validate --full` | Applies Full validation requirements to the source module. | Reports Full validation success or failure. |
| `Build.cmd clean` | Removes abandoned work, incomplete staging candidates, and temporary download parts. | Completed staging builds and persistent package cache are preserved. |

### Options

| Option | Required arguments | Purpose | Default / expected result |
|---|---|---|---|
| `--repo-root PATH` | Repository directory | Selects the repository root. The wrapper passes its resolved repository root automatically. | Inferred from the script location. |
| `--output-root PATH` | Output directory | Selects the build-output root, including the relative persistent pacman cache location. | `<repo-root>\Build-Output`. |
| `--full` | None | Installs configured package targets and applies the Full EnCarve integrations. | Off; Minimal mode. |
| `--keep-work` | None | Retains the extracted MSYS2 working installation for diagnostics. | Off; temporary work is removed. |

**Important:** `validate` targets the checked-in source `EnCarve-MSYS2` directory, not automatically the newest staging build. The MSYS2 package cache is intentionally not removed by `clean`.

## EnCarve-Python Builder

**Entry point**

```bat
Builders\EnCarve-Python\Build\Build.cmd [build|plan|validate|clean] [options]
```

**Purpose:** Discovers and installs the configured WinPython runtime and package set.

### Actions

| Command | Purpose | Expected result |
|---|---|---|
| `Build.cmd plan` | Previews the Minimal WinPython selection. | Prints the selected runtime/archive and Minimal package mode. |
| `Build.cmd plan --full` | Previews the Full WinPython selection. | Prints the selected slim archive and Full package mode. |
| `Build.cmd build` | Builds the default Minimal WinPython environment. | Publishes `Build-Output\Staging\EnCarve-Python-<build-id>\EnCarve-Python`. |
| `Build.cmd build --full` | Builds the Full WinPython slim environment and installs the configured package set. | Publishes the staged runtime and package/build manifests. |
| `Build.cmd validate` | Validates the newest completed staged build using its recorded build mode and Python version. | Reports staged-runtime validation success or failure. |
| `Build.cmd clean` | Removes abandoned temporary build artifacts. | Completed staging builds, verified downloads, logs, status history, and explicitly retained work are preserved. |

### Options

| Option | Required arguments | Purpose | Default / expected result |
|---|---|---|---|
| `--repo-root PATH` | Repository directory | Selects the repository root. The wrapper passes its resolved repository root automatically. | Inferred from the script location. |
| `--output-root PATH` | Output directory | Selects the build-output root. | `<repo-root>\Build-Output`. |
| `--full` | None | Selects the Full WinPython slim archive and installs all package entries in `Build\config\packages.toml`. | Off; Minimal mode. |
| `--keep-work` | None | Retains extracted build work files for diagnostics. | Off; temporary work is removed. |

The builder-host CPython described under [Command conventions](#command-conventions) is separate from the WinPython runtime produced by this builder.

## EnCarve-ToolChains Builder

**Entry point**

```bat
Builders\EnCarve-ToolChains\Build\Build.cmd [build|plan|validate|clean] [options]
```

**Purpose:** Builds portable MinGW-w64 and MSVC toolchains, with optional LLVM/Clang. Minimal builds MinGW and MSVC; Full adds LLVM/Clang.

### Actions

| Command | Purpose | Expected result |
|---|---|---|
| `Build.cmd plan` | Previews the Minimal toolchain selection. | Prints the selected MinGW/MSVC release and toolchain plan. |
| `Build.cmd plan --full` | Previews the Full toolchain selection. | Includes the LLVM/Clang selection in the plan. |
| `Build.cmd build` | Builds MinGW-w64 and portable MSVC plus the Windows SDK. | Publishes `Build-Output\Staging\EnCarve-ToolChains-<build-id>\EnCarve-ToolChains`. |
| `Build.cmd build --full` | Builds the Minimal set plus LLVM/Clang. | Publishes the staged complete toolchain set. |
| `Build.cmd validate` | Selects the newest structurally valid completed staging build and validates the Minimal toolchain set. | Reports compiler/toolchain validation success or failure. |
| `Build.cmd validate --full` | Requires LLVM/Clang in the selected completed staging build as well. | Reports Full toolchain validation success or failure; it does not search older builds if the selected build lacks LLVM/Clang. |
| `Build.cmd validate --module-dir "D:\path\to\EnCarve-ToolChains"` | Validates an explicitly selected module directory. | Validates that directory rather than discovering a staged candidate. |
| `Build.cmd clean` | Removes abandoned candidate and temporary work artifacts. | Downloads, persistent MSVC runner cache, logs, status history, completed staging builds, and explicitly retained work are preserved. |

### Options

| Option | Required arguments | Purpose | Default / expected result |
|---|---|---|---|
| `--repo-root PATH` | Repository directory | Selects the repository root. | Inferred from the script location. |
| `--output-root PATH` | Output directory | Selects the build-output root. | `<repo-root>\Build-Output`. |
| `--module-dir PATH` | Module directory | Supplies an explicit directory for `validate`. | Not set; the builder discovers the newest eligible staged build. |
| `--full` | None | Includes LLVM/Clang in addition to MinGW and MSVC; for `validate`, requires the Full component set. | Off. |
| `--keep-work` | None | Retains temporary extraction files for diagnostics. | Off; temporary work is removed. |
| `--vs VERSION` | `2019`, `2022`, `2026`, or `latest` | Selects the Visual Studio channel used for portable MSVC. | `latest`. |
| `--msvc-version VERSION` | MSVC toolset version, e.g. `14.52` | Requests a specific MSVC toolset version from the upstream portable MSVC workflow. | Omitted; upstream selection is used. |
| `--sdk-version VERSION` | Windows SDK version, e.g. `28000` | Requests a specific Windows SDK version. | Omitted; upstream selection is used. |
| `--accept-msvc-license` | None | Explicitly passes the upstream `--accept-license` switch, bypassing the upstream interactive prompt. | Off. The upstream interactive Y/N prompt remains enabled. |

**MSVC licence awareness:** Do not use `--accept-msvc-license` as a routine convenience flag. Use it only after reviewing the Microsoft terms and confirming that you are authorized to accept them for the intended installation. The builder cannot grant that authority. Without the flag, the upstream script asks interactively; declining stops the MSVC step.

## EnCarve-DotNet Builder

**Entry point**

```bat
Builders\EnCarve-DotNet\Build\Build.cmd [build|plan|validate|clean] [options]
```

**Purpose:** Builds the portable .NET SDK and the project-oriented NuGet layout currently configured around MicrostructureStudio. This is a project-specific workflow, not a general-purpose builder for every .NET repository layout.

### Actions

| Command | Purpose | Expected result |
|---|---|---|
| `Build.cmd plan` | Reads the configured project file, derives the .NET SDK channel, and discovers the current stable SDK release. | Prints SDK channel, archive selection, and hash information. It may retrieve the small project file, but does not download the SDK archive. |
| `Build.cmd plan --full` | Previews the Full NuGet dependency workflow as well as SDK selection. | Reports the Full-mode restore/update plan without performing the runtime build. |
| `Build.cmd build` | Builds the SDK-only Minimal module. | Publishes `Build-Output\Staging\EnCarve-DotNet-<build-id>\EnCarve-DotNet`; portable NuGet directories are created, but no restore or package installation is performed. |
| `Build.cmd build --full` | Builds the SDK and performs the configured NuGet baseline/latest-stable dependency workflow. | Publishes the module with its package cache, package inventory, manifest, and validation results. |
| `Build.cmd validate` | Validates the latest completed staged .NET module. | Reports SDK/runtime-layout and NuGet inventory validation. |
| `Build.cmd validate --module-dir "D:\path\to\EnCarve-DotNet"` | Validates an explicitly selected module directory. | Validates that directory instead of relying on the latest staged build. |
| `Build.cmd clean` | Removes abandoned work/staging candidates and incomplete download parts. | Completed staging builds, SDK downloads, NuGet package cache, logs, and status history are preserved. |

### Options

| Option | Required arguments | Purpose | Default / expected result |
|---|---|---|---|
| `--repo-root PATH` | Repository directory | Selects the repository root. | Inferred from the script location. |
| `--output-root PATH` | Output directory | Selects the build-output root. | `<repo-root>\Build-Output`. |
| `--full` | None | Enables the configured MicrostructureStudio NuGet dependency workflow. | Off; SDK-only Minimal mode. |
| `--module-dir PATH` | Module directory | Supplies an explicit directory for `validate`. | Not set; newest completed staging build is selected. |
| `--project-file PATH` | Local `.csproj` file | Uses a local MicrostructureStudio project file rather than the configured remote/sibling project source. The file is used to infer the SDK channel and drive the current project workflow. | Configured project source. |
| `--keep-work` | None | Retains the temporary project workspace and NuGet restore files for diagnostics. | Off; temporary work is removed. |

**Project scope limitation:** `--project-file` does not make arbitrary solution layouts automatically supported. Projects that depend on sibling source files, `Directory.Build.*`, `global.json`, project references, custom imports, or other repository context need separate validation. See `Builders\EnCarve-DotNet\README.md` before using the override for a different project.


## Build-All Orchestrator

`Build-All.cmd` is the repository-level entry point for coordinating module builds, deployment, and optional local ISO/Zstandard packaging. Run it from any working directory; it resolves the repository root from its own location.

### Command syntax

```bat
Build-All.cmd [--full] [--starter] [--package | --package-only]
```

Options can be supplied in either order. The following combinations are invalid:

- `--package` and `--package-only` cannot be used together.
- `--full` with `--package-only`.

The following combinations are valid, including when supplied in the opposite order:

- `--starter --full`
- `--starter --package`
- `--full --package`
- `--starter --package-only`

Repeated options and unknown arguments are also rejected. Invalid invocations return exit code `2`; see [Invalid argument combinations and exit status](#invalid-argument-combinations-and-exit-status).

| Option | Purpose |
|---|---|
| *(none)* | Build all available modules in Minimal mode, then deploy all eligible staged modules. |
| `--full` | Pass `--full` to each module builder that is invoked. |
| `--starter` | Build/deploy only the recommended Starter Pack: EnCarve-Base, EnCarve-MSYS2, and EnCarve-Python. |
| `--package` | After build and deployment, run the local Packager. |
| `--package-only` | Skip all module builders and deployment; package the existing staged builds. |

### Supported workflows

| Command | Build | Deploy | Package |
|---|---|---|---|
| `Build-All.cmd` | All available modules, Minimal | All available staged modules | No |
| `Build-All.cmd --full` | All available modules, Full | All available staged modules | No |
| `Build-All.cmd --starter` | Base + MSYS2 + Python, Minimal | Starter Pack only | No |
| `Build-All.cmd --starter --full` | Base + MSYS2 + Python, Full | Starter Pack only | No |
| `Build-All.cmd --package` | All available modules, Minimal | All available staged modules | All available staged modules |
| `Build-All.cmd --full --package` | All available modules, Full | All available staged modules | All available staged modules |
| `Build-All.cmd --starter --package` | Starter Pack, Minimal | Starter Pack only | Starter Pack only |
| `Build-All.cmd --starter --full --package` | Starter Pack, Full | Starter Pack only | Starter Pack only |
| `Build-All.cmd --package-only` | None | None | All available staged modules |
| `Build-All.cmd --starter --package-only` | None | None | Existing Starter Pack staging only |

### Module selection and failure behaviour

- **EnCarve-Base is mandatory.** The general workflow stops if its builder entry point is missing or the build fails.
- **Optional modules in the general workflow:** EnCarve-MSYS2, EnCarve-Python, EnCarve-ToolChains, and EnCarve-DotNet. If an optional builder entry point is absent, that module is reported as skipped. If the builder exists but fails, the workflow stops rather than silently continuing.
- **Starter mode requires all three builders:** EnCarve-Base, EnCarve-MSYS2, and EnCarve-Python. A missing required Starter Pack builder is an error.
- Starter deployment and packaging are scoped to Base + MSYS2 + Python. Previously staged ToolChains and DotNet directories are temporarily moved out of the Packager's discovery area and restored after the operation, including when the operation fails.
- In the general workflow, deployment discovers the newest eligible staged payload for each available module according to the deployment rules documented above.

### Package-only operation

`--package-only` is intended for the build-once, package-again workflow. It requires the existing Base build-time CPython runtime, Packager bootstrap, and a staging directory. The Packager then validates the required Base payload and discovers the available staged modules.

```bat
:: Package every module currently represented by valid staging
Build-All.cmd --package-only

:: Package only Base + MSYS2 + Python from existing staging
Build-All.cmd --starter --package-only
```

Package-only does not invoke any `Build.cmd` entry point and does not run `Deploy.cmd`. It does not rebuild module payloads. The Packager may still regenerate missing or changed ISO/Zstandard outputs according to its incremental packaging manifests. Starter package-only requires completed staged payloads for all three Starter Pack modules. It does not require the Base, MSYS2, or Python `Build.cmd` entry points; it does require the existing Base build-time CPython runtime, Packager bootstrap, and Starter Pack selection helper.

The Packager removes stale ISO/Zstandard outputs and metadata for modules absent from the selected packaging set. In Starter mode, ToolChains and DotNet staging directories are restored after packaging, but their old release archives may be removed because those modules are intentionally absent from the current selected set.

### Packaging prerequisites

Packaging requires the shared CPython runtime created by EnCarve-Base and the Packager bootstrap. The bootstrap prepares or locates OSCDIMG and Zstandard as described in [Packager documentation](Packager/README.md). Packaging is optional and is not run unless `--package` or `--package-only` is supplied.

### Invalid argument combinations and exit status

The following argument combinations are invalid:

- `--package` and `--package-only` cannot be used together.
- `--full` with `--package-only`, because package-only does not build modules.

Repeated options and unknown arguments are also rejected. Invalid arguments and missing required entry points return exit code `2`.

- A failed build, deployment, or packaging stage returns a non-zero exit code and prevents later stages from running.
- Successful completion returns exit code `0`.

For lower-level module build commands, deployment details, and direct Packager invocation, see the corresponding sections in this Command Reference.

## Deployment and launcher

Deployment is separate from the builders. It wires the newest eligible staged modules into a local launcher directory without copying the large runtime module payloads.

### Build the native launcher

```bat
EnCarveLauncherBuilder\build-msvc.cmd
```

| Item | Details |
|---|---|
| Purpose | Compiles the native Win32 launcher and embeds its CMD resources. |
| Required environment | Open an x64 MSVC Developer Command Prompt where `cl.exe`, `link.exe`, and `rc.exe` are available in `PATH`. |
| Required arguments | None. |
| Optional arguments | None. |
| Expected result | `EnCarveLauncherBuilder\EnCarve.exe` is created and checked for existence and non-zero size. |

Rebuild this executable after changing launcher C++ source, resource files, or embedded CMD scripts.

### Deploy staged modules

```bat
Deploy.cmd
```

`Deploy.cmd` invokes `Deploy.PS1`. It accepts no command-line arguments.

| Item | Details |
|---|---|
| Purpose | Selects and validates staged module payloads, then creates or refreshes the local launcher directory and module map. |
| Required inputs | `Build-Output\Staging\`, a valid staged `EnCarve-Base`, and `EnCarveLauncherBuilder\EnCarve.exe`. |
| Optional inputs | Staged `EnCarve-MSYS2`, `EnCarve-Python`, `EnCarve-ToolChains`, and `EnCarve-DotNet` modules. |
| Expected result | `EnCarve\EnCarve.exe` and `EnCarve\EnCarve-Modules.cmd`. The map contains absolute paths to selected staging payloads. Large module payloads remain in staging; deployment creates no module copies or junctions. |

EnCarve-Base is mandatory. Missing optional modules are allowed and receive empty paths in the module map. For each module, deployment selects the newest matching staging directory whose module payload directory exists; an incomplete selected payload causes deployment to fail rather than silently falling back to an older build.

Launch the deployed environment with:

```bat
EnCarve\EnCarve.exe
```

The launcher displays its terminal selection, then starts the selected environment supported by the deployed modules.

## Local ISO and Zstandard packaging

### Recommended packaging entry point

Run from the repository root:

```bat
python Packager\bootstrap.py
```

| Item | Details |
|---|---|
| Purpose | Prepares the external packaging tools and launches the PowerShell ISO/Zstandard packager. |
| Required arguments | None. |
| Optional arguments | None are defined by the bootstrap script. |
| Prerequisites | Windows, Python 3.10+, PowerShell, internet access for missing tools, and WinGet when OSCDIMG is not already available. |
| Expected result | Local ISO and `.iso.zst` images, a refreshed launcher copy, and `checksum.txt` under `Packager\release\`. |

The bootstrap reuses OSCDIMG when it is discoverable, otherwise installs it through WinGet (`Microsoft.OSCDIMG`). It downloads Zstandard from the official `facebook/zstd` GitHub release and keeps the downloaded tool under `Packager\.tools`. These tools are local packaging dependencies, not committed runtime binaries.

The packager requires a staged EnCarve-Base payload. The other four modules are optional and are packaged when available. It creates ISO and `.iso.zst` outputs, tests each compressed archive, and writes SHA-256 checksums automatically. The launcher is copied from `EnCarveLauncherBuilder\EnCarve.exe` into `Packager\release\EnCarve.exe`.

### Lower-level packaging wrapper

```bat
Packager\mkisozst-oscdimg.cmd
```

This invokes `mkisozst-oscdimg.ps1` directly. It expects `oscdimg.exe` and `zstd.exe` to be available through the `ENCARVE_OSCDIMG` / `ENCARVE_ZSTD` environment variables or beside the PowerShell script. The wrapper pauses before exiting; the bootstrap command above is the recommended entry point for a normal run.

### Legacy checksum helper

```bat
Packager\checkgen.cmd
```

This legacy helper expects both `.iso` and `.iso.zst` files for **all five** modules in the Packager script directory and writes `checksum.txt` there. It is not the normal optional-module packaging path. The recommended `python Packager\bootstrap.py` workflow already generates checksums in `Packager\release\checksum.txt` for the artifacts actually produced.

## Tests

### Run the complete repository test suite

```bat
test-all.cmd
```

| Item | Details |
|---|---|
| Purpose | Runs all builder, third-party-notice, documentation, and shared-CPython contract test groups. |
| Required arguments | None. |
| Optional configuration | Set `PYTHON` to a Python executable before invoking the command to select the interpreter explicitly. Otherwise it searches for `python`, then `py -3`. |
| Prerequisites | Python 3.11+ and Windows PowerShell 5.1+. |
| Expected result | A group-by-group summary. Exit code `0` means all groups passed; exit code `1` means at least one group failed, was missing, or could not run. |

This test runner covers:

- Five builder test suites under `Builders\<Module>\Build\tests`.
- `ThirdPartyNotices\tests`.
- `Tests\Documentation`.
- `Builders\EnCarve-Base\Build\tests\test_shared_cpython.ps1`.

A passing unit/contract suite does not replace full Windows builds, live upstream downloads, deployment, packaging, or runtime smoke tests.

### Run one builder's Python unit tests

Use a development Python 3.11+ interpreter and run the relevant command from the repository root:

```bat
python -m unittest discover -s Builders\EnCarve-Base\Build\tests -v
python -m unittest discover -s Builders\EnCarve-MSYS2\Build\tests -v
python -m unittest discover -s Builders\EnCarve-Python\Build\tests -v
python -m unittest discover -s Builders\EnCarve-ToolChains\Build\tests -v
python -m unittest discover -s Builders\EnCarve-DotNet\Build\tests -v
```

Each command discovers and runs the selected builder's `test*.py` files. A non-zero process exit indicates a test failure or test-runner error.

Run the shared CPython contract test through its CMD wrapper:

```bat
Builders\EnCarve-Base\Build\tests\test_shared_cpython.cmd
```

It invokes Windows PowerShell internally and returns the PowerShell test's exit code.

### Third-party notices tests

```bat
python -m unittest discover -s ThirdPartyNotices\tests -v
```

Expected result: the component-discovery, licence-file collection, inventory-model, and report tests execute; a non-zero exit indicates failure.

### Documentation tests

```bat
Tests\Documentation\Run-Tests.cmd
```

The CMD wrapper invokes `Run-Tests.ps1`, which runs the documentation regression suite with `python -m unittest discover`. Alternatively:

```bat
python -m unittest discover -s Tests\Documentation -p "test_*.py" -v
```

## Documentation website and PDF

### Stage repository Markdown

From the repository root:

```bat
python tools\docs\build_docs.py
```

**Purpose:** Recursively discovers eligible repository Markdown files, recreates the generated `docs\` staging tree, rewrites local Markdown links, copies referenced local assets, inserts source breadcrumbs, and prepares `mkdocs.generated.yml` when the navigation manifest requests manual/mixed ordering.

**Required arguments:** None.

**Optional arguments:** None are defined by this script.

**Expected result:** A fresh `docs\` directory and, when explicit navigation is requested, a generated `mkdocs.generated.yml`. Both are generated build output and should not be committed.

### Preview the documentation site

Install the documentation requirements once:

```bat
python -m pip install -r requirements-docs.txt
```

Then serve the generated documentation. When `mkdocs.generated.yml` exists:

```bat
python -m mkdocs serve --config-file mkdocs.generated.yml
```

When no generated configuration exists, use the repository's normal MkDocs configuration:

```bat
python -m mkdocs serve
```

### Build the documentation site

After staging Markdown and installing `requirements-docs.txt`:

```bat
python -m mkdocs build --strict
```

When a generated navigation configuration exists:

```bat
python -m mkdocs build --strict --config-file mkdocs.generated.yml
```

Expected result: the generated website is written to the configured site directory (`site\` by default). Strict mode makes MkDocs report warnings as build failures.

### Generate and validate the consolidated PDF

Recommended command from the repository root:

```bat
Build-PDF.cmd
```

The script installs the documentation and PDF requirements, runs documentation regression tests, ensures Playwright Chromium is installed, stages Markdown and assets, prepares the timestamp stylesheet, builds the site with PDF export enabled, adds the centered clickable source-commit header, and validates PDF layout/text integrity.

**Required arguments:** None.

**Expected result:** `site\pdf\EnCarve-Documentation.pdf`, after successful generation and validation. PDF dependencies are listed in `requirements-docs-pdf.txt`.

### Published documentation

The GitHub Actions workflow `.github\workflows\docs.yml` runs on pushes to `main` and on manual `workflow_dispatch`. It runs the documentation tests, builds the website and PDF, validates the PDF, and deploys the generated site to GitHub Pages. Publishing the documentation does not publish prebuilt runtime modules.

## Typical workflows

### First minimal local environment

```bat
Builders\EnCarve-Base\Build\Build.cmd plan
Builders\EnCarve-Base\Build\Build.cmd build
Builders\EnCarve-Python\Build\Build.cmd plan
Builders\EnCarve-Python\Build\Build.cmd build
Deploy.cmd
EnCarve\EnCarve.exe
```

The Base builder requires 7-Zip for its configured package extraction. The repository already contains `EnCarveLauncherBuilder\EnCarve.exe`, which `Deploy.cmd` copies into the deployment directory. You do not need MSVC Build Tools or an x64 MSVC Developer Command Prompt for this first-run workflow. Rebuild the launcher only after changing its C++ source, resources, or embedded CMD scripts; see [Native Launcher Builder](EnCarveLauncherBuilder/README.md). For a guided walkthrough and troubleshooting, see [EnCarve First-Run Guide](GETTING-STARTED.md).

### Full scientific C/C++ development environment

```bat
Builders\EnCarve-MSYS2\Build\Build.cmd plan --full
Builders\EnCarve-MSYS2\Build\Build.cmd build --full
Builders\EnCarve-ToolChains\Build\Build.cmd plan --full
Builders\EnCarve-ToolChains\Build\Build.cmd build --full
```

Add `EnCarve-Python` or `EnCarve-DotNet` builds when those environments are needed. Full modes can require substantially more disk space and network downloads than Minimal modes.

### Validate and test before deployment

```bat
test-all.cmd
Builders\EnCarve-Base\Build\Build.cmd validate
Builders\EnCarve-MSYS2\Build\Build.cmd validate --full
Builders\EnCarve-Python\Build\Build.cmd validate
Builders\EnCarve-ToolChains\Build\Build.cmd validate --full
Builders\EnCarve-DotNet\Build\Build.cmd validate
```

The validation targets differ by builder; consult the module-specific sections above before interpreting a successful result as validation of a particular staged build.

## Related documentation

- [EnCarve First-Run Guide](GETTING-STARTED.md)
- [EnCarve-Base Builder](Builders/EnCarve-Base/README.md)
- [EnCarve-MSYS2 Builder](Builders/EnCarve-MSYS2/README.md)
- [EnCarve-Python Builder](Builders/EnCarve-Python/README.md)
- [EnCarve-ToolChains Builder](Builders/EnCarve-ToolChains/README.md)
- [EnCarve-DotNet Builder](Builders/EnCarve-DotNet/README.md)
- [EnCarve Packager](Packager/README.md)
- [Documentation Website](tools/docs/README.md)
- [Native Launcher Builder](EnCarveLauncherBuilder/README.md)