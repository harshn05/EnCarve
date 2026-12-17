# EnCarve-DotNet

**An evolving portable .NET SDK environment for Windows development.**

EnCarve-DotNet is an early-stage module that provides a portable .NET SDK together with a NuGet package environment. It was introduced to explore a managed .NET desktop application workflow alongside native C/C++ code, including the practicalities of C#/.NET and native-code interoperability.

[MicrostructureStudio](https://github.com/harshn05/MicrostructureStudio) is the small, public prototype currently used to exercise this workflow. It combines an Avalonia/.NET managed application layer with a native C++ core. The module's current setup and automated builder are therefore centred on this project. The module is expected to evolve as the .NET workflow and its requirements become clearer; it should not yet be read as a fully general-purpose .NET project builder.

The SDK is downloaded directly from Microsoft's official Windows x64 distribution channel. The SDK and its NuGet dependencies are kept together so that development can continue without repeatedly downloading packages or depending on a system-wide .NET installation.

This README is manual-first: it explains the runtime module and how to use it. The automated build process is documented separately in the [EnCarve-DotNet Builder README](../Builders/EnCarve-DotNet/README.md).

---

## 1. Original Manual Setup

The first EnCarve-DotNet module was assembled manually, before any builder scripts existed.

The initial setup was deliberately simple:

1. Download the official Windows x64 .NET SDK binary ZIP from Microsoft.
2. Extract the ZIP contents directly into the `EnCarve-DotNet` directory.
3. Configure the portable .NET and NuGet environment through the existing EnCarve loader.
4. Compile MicrostructureStudio using its normal build workflow.

The original manual installation used **.NET SDK 11.0.100**, downloaded on December 2, 2026.

[Original .NET SDK 11.0.100 Windows x64 binary ZIP](https://dotnet.microsoft.com/en-us/download/dotnet/thank-you/sdk-11.0.100-windows-x64-binaries-zip)

This version is recorded here as part of the module's history. It is not a version restriction for future builds.

The SDK's official Windows x64 binary ZIP, downloaded from Microsoft, was used instead of the Windows installer. No system-wide .NET installation or registry configuration was needed.

### 1.1 Original directory structure

The extracted SDK provides the usual .NET directory layout:

```text
EnCarve-DotNet/
├── LICENSE.txt
├── ThirdPartyNotices.txt
├── dnx.cmd
├── dotnet.exe
│
├── host/
│   └── fxr/
│
├── packs/
│   ├── Microsoft.AspNetCore.App.Ref/
│   ├── Microsoft.NETCore.App.Host.win-x64/
│   ├── Microsoft.NETCore.App.Ref/
│   └── Microsoft.WindowsDesktop.App.Ref/
│
├── sdk/
├── sdk-manifests/
├── shared/
├── templates/
│
└── NuGet/
    ├── HttpCache/
    ├── Packages/
    └── PluginsCache/
```

The NuGet scratch directory is not stored here; it remains user-local at `%LOCALAPPDATA%\NuGet\Scratch`.

The `NuGet` directory is not part of the extracted SDK archive. It is the portable NuGet package environment created and populated through normal project compilation.

---

## 2. NuGet: The Key to Portability

The most important part of EnCarve-DotNet, apart from the SDK itself, is its `NuGet/Packages` directory.

This is the NuGet global-packages cache used by the current prototype project. It was not populated by manually downloading individual packages or maintaining a separate package list. The normal .NET build process populated it automatically.

### 2.1 How the original workflow worked

Before compiling MicrostructureStudio, the .NET environment was initialized from an open EnCarve terminal:

```bat
call "%ENCARVE_BASE%\_Toolchains\loadenv_DotNet.cmd"
```

The loader locates the .NET SDK and configures the portable NuGet environment.

In particular, it sets:

```bat
set "NUGET_ROOT=%DOTNET_ROOT%\NuGet"
set "NUGET_PACKAGES=%NUGET_ROOT%\Packages"
set "NUGET_HTTP_CACHE_PATH=%NUGET_ROOT%\HttpCache"
set "NUGET_PLUGINS_CACHE_PATH=%NUGET_ROOT%\PluginsCache"
set "NUGET_SCRATCH=%LOCALAPPDATA%\NuGet\Scratch"
```

Consequently, the .NET SDK uses the `NuGet/Packages` directory inside EnCarve-DotNet instead of the default user-profile NuGet package directory.

No special NuGet commands or CMake modifications are required. The environment is inherited by applications launched from the EnCarve terminal.

### 2.2 First compilation

On the first MicrostructureStudio compilation, the normal .NET build process performs NuGet dependency restoration. The SDK automatically resolves and downloads the required direct and transitive dependencies into `NuGet/Packages`.

There is no need to download these packages separately or copy them manually. Each package is stored in its own package-ID and version directory, including metadata, libraries, reference assemblies, build files, analyzers and runtime-specific assets supplied by that package.

The cache may contain dependencies for multiple platforms, depending on the project's resolved dependency graph.

### 2.3 Subsequent compilations

Once the dependencies have been downloaded, subsequent compilations reuse the packages already present in `NuGet/Packages`.

```text
First compilation:
    Restore dependencies from NuGet.org
                    |
                    v
    Store packages in NuGet/Packages
                    |
                    v
    Compile the application

Subsequent compilations:
    Reuse NuGet/Packages
                    |
                    v
    Compile the application
```

As long as the required package versions are present and the dependency configuration has not changed, subsequent restores can reuse the local packages without downloading them again.

An offline compilation is therefore possible once the required packages have been restored successfully. Adding or changing dependencies, package versions, target frameworks or runtime identifiers may require additional packages and an initial online restore.

### 2.4 NuGet directory policy

| Directory | Purpose | Treatment |
|---|---|---|
| `NuGet/Packages` | Direct and transitive project dependencies | **Preserve** |
| `NuGet/HttpCache` | Temporary HTTP and metadata cache | Disposable |
| `NuGet/PluginsCache` | NuGet plugin cache | Preserve or recreate as needed |
| `%LOCALAPPDATA%\NuGet\Scratch` | NuGet temporary scratch data | User-local |

**Important:** Do not confuse the HTTP cache with the global-packages cache. `HttpCache` can be cleared after use. `Packages` is the important portable dependency store and must be retained.

---

## 3. Automated Builder

After the manual setup was working, an independent builder was introduced to reproduce and maintain the module. It is an evolving implementation of the current prototype workflow, not a claim that every .NET project layout has been validated.

The builder supports two modes:

- **Minimal mode (default):** Downloads the official Windows x64 .NET SDK binary ZIP directly from Microsoft and stages it locally. It creates the portable NuGet directory layout, but does not restore, update or install NuGet packages. `NuGet/Packages` remains empty.
- **Full mode (`--full`):** Performs the baseline and latest-stable dependency workflows for the configured project and populates the portable NuGet package cache.

Both modes validate the SDK and finalize a completed timestamped module in local staging.

The builder does not install .NET system-wide, modify the Windows registry, or modify the source project repository.

See the [EnCarve-DotNet Builder documentation](../Builders/EnCarve-DotNet/README.md) for its current project-source selection, build modes, dependency workflow and limitations.

---

## 4. Deployment and Environment Integration

EnCarve uses path-based deployment for its runtime modules.

The deployment script writes the selected DotNet staging directory into:

```text
EnCarve/EnCarve-Modules.cmd
```

The generated configuration includes:

```bat
set "ENCARVE_MODULE_DOTNET_DIR=<absolute path to EnCarve-DotNet>"
```

The shared Base module's `loadenv_DotNet.cmd` uses this path to locate the SDK.

### Initialize .NET

From an open EnCarve terminal:

```bat
call "%ENCARVE_BASE%\_Toolchains\loadenv_DotNet.cmd"
```

The loader configures `DOTNET_ROOT`, `DOTNET_ROOT_X64`, `DOTNET_MULTILEVEL_LOOKUP`, the portable SDK path, and the NuGet cache paths. Applications launched from that terminal inherit the portable .NET and NuGet environment.

---

## 5. Offline Portability

The portable NuGet environment is intended to avoid repeated dependency downloads and permit development without an active internet connection.

The practical workflow is:

1. Initialize the .NET environment using `loadenv_DotNet.cmd`.
2. Perform the first online compilation or restore to populate the portable NuGet package cache.
3. Retain `NuGet/Packages` with the EnCarve-DotNet module.
4. Disconnect from the internet.
5. Restore and compile again using the same project dependency configuration.

If all required packages and SDK components are already available locally, the project can restore from the portable cache and compile without contacting NuGet.org. Changes to project dependencies may require an online restore first.

The original MicrostructureStudio workflow was tested with the internet deliberately disabled after its required packages had been cached. This is a recorded test of that prototype configuration, not a guarantee for every .NET project.

---

## 6. Design Principles and Current Scope

- Keep the .NET SDK self-contained and portable.
- Download the official Windows x64 binary ZIP directly from Microsoft.
- Keep NuGet packages alongside the SDK.
- Let normal project compilation populate the NuGet package cache.
- Preserve previously downloaded package versions.
- Treat the HTTP cache as disposable, not the global-packages cache.
- Avoid machine-wide installations and registry dependencies.
- Keep the original manual setup documented even after automating it.
- Validate actual offline project compilation, not only SDK availability.
- Treat the current MicrostructureStudio integration as a prototype-driven starting point that can evolve as additional .NET workflows are explored.

---

## Related Projects

- [EnCarve](https://github.com/harshn05/EnCarve)
- [MicrostructureStudio](https://github.com/harshn05/MicrostructureStudio)

---

*EnCarve-DotNet: a portable .NET SDK and NuGet environment, currently shaped around an evolving desktop-application prototype.*
