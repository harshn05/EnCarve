# EnCarve-DotNet Builder

The EnCarve-DotNet Builder is an early-stage builder for a portable Windows x64 .NET SDK module and its NuGet package cache. Its current configuration is centred on [MicrostructureStudio](https://github.com/harshn05/MicrostructureStudio), the small Avalonia/.NET and native C++ prototype used to develop and exercise the EnCarve .NET workflow.

The builder is maintained separately from the runtime module. It does not install .NET system-wide, change the registry, or modify the MicrostructureStudio repository.

The current implementation should be understood as a project-specific starting point that can evolve. It is not yet a validated, general-purpose builder for arbitrary .NET repository layouts.

## What it builds

- The latest stable .NET SDK binary ZIP for the channel inferred from the configured project's `TargetFramework` / `TargetFrameworks` property.
- A portable NuGet directory layout with `Packages`, `HttpCache`, and `PluginsCache` directories, plus `PackageInventory.json`.
- In **default/minimal mode**, only the .NET SDK is installed. No NuGet restore, package update, or package installation is performed, and `NuGet/Packages` remains empty.
- In **full mode** (`--full`), the builder performs the baseline and latest-stable dependency workflow for the configured project and populates the portable NuGet package cache.
- A `Build-Manifest.json` with the selected SDK release, official archive hash, project file hash, build mode, package inventory, and validation results.

The SDK channel is derived from the selected project's `TargetFramework` / `TargetFrameworks` property. For example, `net11.0` selects the .NET `11.0` release channel. The exact SDK patch/build version is not pinned in builder configuration: the builder reads the channel's current `latest-sdk` value from Microsoft's official release index at build time. It selects the Windows x64 ZIP by RID and URL/name pattern, then verifies its SHA-512 digest before extraction. It uses the binary ZIP, not the Windows installer.

## Current project-source configuration

The default project is configured in `Build/config/runtime.toml`:

- Repository: `https://github.com/harshn05/MicrostructureStudio`
- Branch: `main`
- Project file: `managed/MicrostructureStudio.csproj`

The builder first looks for a sibling local checkout at `../MicrostructureStudio/managed/MicrostructureStudio.csproj`. If that checkout is unavailable, it downloads the configured project file from the configured branch. This default keeps the builder aligned with the prototype used alongside EnCarve.

The `--project-file` option selects a local `.csproj` file instead of the configured remote/sibling project source. The builder reads that file to infer the SDK channel and uses it for the NuGet workflow. This is a useful source override, but it does not mean every arbitrary .NET solution layout, multi-project dependency, custom MSBuild import, or repository-level build convention has been tested or is automatically supported. In particular, the builder currently stages a project-file copy in its own temporary project workspace; projects that rely on sibling source files, `Directory.Build.*`, `global.json`, project references, or other repository context need separate validation.

## Build modes

The default build is **minimal**. It does not run any NuGet operation that downloads or installs packages. The project file is still read to infer the .NET SDK channel. NuGet directory paths are created so the portable loader has the expected layout.

The **full** build (`--full`) retains the dependency workflow described below.

## NuGet dependency workflow

For the configured MicrostructureStudio project, the builder uses a temporary copy of the selected project file and performs two restore paths with the staged SDK:

1. **Baseline restore:** restore the project exactly as authored for `win-x64` with self-contained publishing enabled. This captures the package versions required by the project's current `PackageReference` entries, including RID-specific native asset packages.
2. **Latest-stable update:** run `dotnet package update` to move direct `PackageReference` entries to the highest stable versions available from NuGet.org.
3. Restore the updated project, promote resolved transitive packages into temporary `PackageReference` entries, and update those to their highest stable versions too.
4. Repeat the dependency graph scan if updated packages introduce new transitive dependencies. The builder stops after eight update passes rather than finalizing a dependency graph that has not converged.
5. Validate dependency ranges and conflicts. If NuGet reports a package downgrade or incompatible graph, the builder fails rather than accepting an inconsistent cache.

Both the baseline and latest-stable graphs are retained in the portable `NuGet/Packages` cache. The builder also merges complete package versions from the existing `EnCarve-DotNet/NuGet/Packages` source cache and the newest completed staging module before restoring. This prevents packages required by the current project's baseline references from disappearing merely because the latest-stable graph selected different versions.

The temporary project file is not copied back into the original project checkout. The latest-stable update is recorded in `NuGet/PackageInventory.json`; the application project remains under the user's control. To make an application compile against newly updated direct package versions, update its project references separately. The baseline graph preserves the versions needed by the unmodified project.

SDK-owned framework/runtime packs remain aligned with the selected .NET SDK. They are not independently upgraded as ordinary NuGet packages.

The builder uses NuGet.org explicitly for this operation. Prerelease package versions are not requested. Exact resolved versions are recorded in `NuGet/PackageInventory.json`.

## NuGet folder policy

The module layout is:

```text
EnCarve-DotNet/
├── dotnet.exe
├── LICENSE.txt
├── ThirdPartyNotices.txt
├── dnx.cmd
├── host/
├── packs/
├── sdk/
├── sdk-manifests/
├── shared/
├── templates/
├── NuGet/
│   ├── Packages/             # Packages for the configured project workflow
│   ├── HttpCache/            # Empty/disposable; recreated by the loader
│   ├── PluginsCache/         # Empty initially; recreated by the loader
│   └── PackageInventory.json
└── Build-Manifest.json
```

In minimal mode, `NuGet/Packages` is created but remains empty. In full mode, it contains complete package versions from both the project-as-authored baseline graph and the latest-stable update graph. Existing complete package versions in the local `EnCarve-DotNet/NuGet/Packages` source directory and the newest completed staging module are merged forward rather than discarded. A separate persistent cache under `Build-Output/Cache/EnCarve-DotNet/NuGet/Packages` avoids repeat downloads between builds. The package inventory distinguishes the baseline graph, latest-stable graph, and actual package folders carried by the module. Framework/reference packs already supplied by the selected SDK remain under the SDK's `packs/` directory and are recorded separately; they are not copied into `NuGet/Packages` a second time.

The HTTP cache and NuGet scratch data are not copied into the runtime module. The loader places scratch data in the user's local NuGet scratch directory.

## Requirements

- Windows x64.
- Internet access to Microsoft's .NET release metadata and SDK archive.
- Internet access to the configured MicrostructureStudio GitHub project file. Full mode additionally requires NuGet.org access.
- The shared builder-host CPython runtime. `Build.cmd` automatically bootstraps CPython 3.14.11 under `Builders\EnCarve-Base\Build\runtime` when it is missing or invalid. A fresh checkout does not require a system Python installation.
- Enough free disk space for the SDK archive, extraction, NuGet download cache, staging, and package-cache copy.

There is no need to run the EnCarve-Base Builder first solely to prepare Python. The DotNet wrapper bootstraps the shared builder-host runtime automatically. Run the Base Builder separately only when you also want to build the EnCarve-Base runtime module.

## Commands

Run from the EnCarve repository root:

```bat
Builders\EnCarve-DotNet\Build\Build.cmd plan
Builders\EnCarve-DotNet\Build\Build.cmd build
Builders\EnCarve-DotNet\Build\Build.cmd build --full
Builders\EnCarve-DotNet\Build\Build.cmd validate
Builders\EnCarve-DotNet\Build\Build.cmd clean
```

When a sibling `MicrostructureStudio` checkout exists, the builder uses it automatically. Otherwise, it downloads the configured project file. Use `--project-file` to select a local `.csproj` explicitly:

```bat
Builders\EnCarve-DotNet\Build\Build.cmd build --project-file "D:\src\MicrostructureStudio\managed\MicrostructureStudio.csproj"
```

The selected project's target framework determines which .NET SDK channel is used. See **Current project-source configuration** above for the current limits of this override.

Use a different output root:

```bat
Builders\EnCarve-DotNet\Build\Build.cmd build --output-root "D:\EnCarve-Build-Output"
```

Keep the temporary project and NuGet HTTP cache for diagnostics:

```bat
Builders\EnCarve-DotNet\Build\Build.cmd build --keep-work
```

`plan` downloads only the small project file, derives its .NET SDK channel, discovers the current stable SDK, and prints the selected archive and hash without downloading the SDK archive. It reports minimal mode by default; pass `--full` to inspect the full NuGet workflow. `validate` checks the latest completed staging build, or a directory supplied through `--module-dir`.

## Build output

```text
Build-Output/
├── Build-Status/
│   └── EnCarve-DotNet-<build-id>.json
├── Cache/
│   └── EnCarve-DotNet/
│       └── NuGet/Packages/       # Persistent NuGet global-packages cache
├── Downloads/
│   └── EnCarve-DotNet/           # Verified SDK binary ZIP
├── Locks/
│   └── EnCarve-DotNet.lock
├── Logs/
│   └── EnCarve-DotNet-<build-id>.log
├── Staging/
│   ├── .EnCarve-DotNet-<build-id>.building/
│   └── EnCarve-DotNet-<build-id>/
│       ├── Build-Status.json
│       └── EnCarve-DotNet/
└── Work/
    └── EnCarve-DotNet-<build-id>/  # Removed after build unless --keep-work
```

The original `EnCarve-DotNet` source directory is not modified. A build is first assembled in a temporary staging candidate, validated, and then finalized by a same-volume rename as a timestamped completed staging build.

## Deployment integration

`Deploy.PS1` selects the newest staging directory containing a `EnCarve-DotNet` module directory and adds its path to `EnCarve/EnCarve-Modules.cmd` as:

```bat
set "ENCARVE_MODULE_DOTNET_DIR=D:\...\Build-Output\Staging\EnCarve-DotNet-<build-id>\EnCarve-DotNet"
```

`EnCarve-Base/_Toolchains/loadenv_DotNet.cmd` prefers this path-based entry. The traditional extracted-folder and ISO lookup paths remain available when no module map is present. Run the loader from an open EnCarve terminal with:

```bat
call "%ENCARVE_BASE%\_Toolchains\loadenv_DotNet.cmd"
```

The loader sets `DOTNET_ROOT`, `DOTNET_ROOT_X64`, disables multi-level lookup, adds the portable SDK to `PATH`, and points `NUGET_PACKAGES`, `NUGET_HTTP_CACHE_PATH`, and `NUGET_PLUGINS_CACHE_PATH` into the module's `NuGet` directory. NuGet scratch remains user-local. Applications launched from that EnCarve terminal inherit the portable package path; no CMake-specific NuGet configuration is required.

## Validation and tests

Run the builder tests with a development Python interpreter:

```bat
python -m unittest discover -s Builders\EnCarve-DotNet\Build\tests -v
```

The tests cover release selection, stable SDK asset selection, archive integrity/path safety, NuGet project-reference parsing, configuration validation, and runtime module validation.

A full Windows build is still required to verify the live SDK archive, `dotnet package update`, NuGet.org restore, runtime-specific package graph, and portable `dotnet.exe` execution on the target machine.

## Build-server lifecycle

For .NET 11, the builder disables persistent MSBuild server/node reuse in its process environment and explicitly runs `dotnet build-server shutdown` before finalizing staging or removing the staged SDK. This prevents SDK processes from retaining handles to the temporary staging directory during the final rename.
