# The Evolution of EnCarve-DotNet

EnCarve-DotNet is the newest module in the EnCarve family. It began as a practical experiment in building a desktop application with a managed .NET interface alongside native C++ code.

## The prototype that started it

[MicrostructureStudio](https://github.com/harshn05/MicrostructureStudio) is a small public prototype built with an Avalonia/.NET managed interface and a native C++ core. It provides a concrete project in which to explore the .NET desktop workflow, C# development, and the boundary between managed code and native code.

The module was introduced to make that exploration possible within the existing EnCarve environment, without depending on a conventional machine-wide .NET SDK installation. MicrostructureStudio is the current reference project for the module, not a statement that the module's long-term scope is limited to this one application.

## The first manual setup

The first EnCarve-DotNet module was assembled manually. The official Windows x64 binary ZIP of the .NET SDK was extracted directly into the `EnCarve-DotNet` directory, and the EnCarve-Base loader was configured to set `DOTNET_ROOT` and the related environment variables.

The initial SDK used for this setup was .NET SDK 11.0.100.

## Understanding the NuGet cache

The first normal MicrostructureStudio restore populated the NuGet global package cache automatically. There was no need to download each package manually. This clarified an important distinction in the portable environment: the `Packages` cache is part of what makes the setup useful offline, while some other caches are disposable and can be recreated.

The `Packages` cache is retained. The `HttpCache` is disposable, and transient scratch data can be recreated. Framework packs remain in the SDK's `packs` directory rather than being treated as ordinary NuGet packages.

## The offline test

A key test was to disconnect the machine from the internet and build and run MicrostructureStudio using the portable SDK and the populated package cache. The application built and ran successfully offline.

That test established that the module needed to preserve more than the SDK executable files. It also needed the package state required by the prototype so that a working development environment could be carried and reused without a network connection.

## From manual installation to a Builder

After the manual setup was working, a builder was introduced to automate SDK acquisition and package-cache preparation for the current project workflow. It infers the SDK channel from the project's target framework, discovers the latest stable SDK in that channel, downloads the Windows x64 ZIP, and verifies it using Microsoft's release metadata.

For the configured MicrostructureStudio project, the builder can locate a neighbouring checkout or use an explicitly supplied local project file. It captures the baseline dependency graph and also prepares a latest-stable package graph. Package resolution is processed iteratively, with a bounded number of passes, and the resulting package inventory is recorded.

The builder works on a temporary project copy. It does not rewrite the original project file. Its current configuration and workflow remain centred on MicrostructureStudio; the explicit project-file option is a source-selection override and should not be interpreted as proof that arbitrary project layouts have been validated.

## Integration with EnCarve-Base

EnCarve-Base provides the loader used to activate the .NET environment:

```bat
call "%ENCARVE_BASE%\_Toolchains\loadenv_DotNet.cmd"
```

The loader configures the portable SDK location and NuGet package-cache location so that .NET tools can be used from the regular EnCarve terminal environment.

## What EnCarve-DotNet provides today

EnCarve-DotNet provides a portable .NET SDK environment together with NuGet package state for the current prototype workflow. It began with MicrostructureStudio as a practical way to explore a managed desktop UI and native C++ integration. The module is still at an early stage and is expected to evolve as the .NET development workflow is explored further.

Its current architectural direction follows the rest of EnCarve: acquire and stage the toolchain independently, integrate it through Base, retain the files needed for offline work, and avoid modifying the application source merely to accommodate the portable environment.
