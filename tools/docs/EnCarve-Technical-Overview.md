---
title: "EnCarve Technical Overview"
---

# EnCarve Technical Overview

EnCarve is a modular Windows development environment for scientific computing, native software development, Python, .NET, and general-purpose engineering work. It brings together development tools, compilers, libraries, programming environments, terminals, and command-line utilities while keeping the major runtime environments independently maintainable.

This chapter provides the system-level view needed to understand the rest of this manual. It explains the boundaries between runtime modules and their builders, how a build produces a locally deployable module, and where to find the detailed instructions for each part of EnCarve.

## The Meaning Behind EnCarve

The name **EnCarve** is derived from *Environment Carving*.

The idea reflects the central philosophy behind the project: transforming a collection of independent software components into a carefully structured and integrated development environment.

Modern development environments are rarely built from a single tool. They bring together compilers, libraries, interpreters, package managers, build systems, utilities, and supporting applications, each evolving independently.

EnCarve approaches this complexity through a process of deliberate selection, configuration, integration, and validation.

Much like carving transforms raw material into a carefully shaped form, EnCarve takes upstream software components and shapes them into a cohesive, portable, and modular development environment.

The name therefore represents more than the assembly of software packages. It represents an engineering approach built around **precision, modularity, integration, and consistency**.

## 1. The Design: One Environment, Independent Modules

EnCarve is not built as one monolithic installation. Its capabilities are divided into runtime modules, each with its own builder and documentation. This separation allows a module to be built, validated, updated, and deployed independently without rebuilding every other module.

The runtime is assembled from five modules:

<div class="module-summary-table" markdown="1">

| Runtime module | Responsibility | Principal contents |
|---|---|---|
| **EnCarve-Base** | Shared foundation and common user workflow | Terminals, utilities, configurations, environment loaders, workflow helpers, and shared tools |
| **EnCarve-MSYS2** | GNU development and scientific computing environment | MSYS2 UCRT64, GNU toolchain, and configured development and scientific packages |
| **EnCarve-Python** | Dedicated Python environment | Portable WinPython distribution and, in Full mode, configured Python packages |
| **EnCarve-ToolChains** | Native compiler toolchains | MinGW-w64, portable MSVC, Windows SDK, and LLVM/Clang in Full mode |
| **EnCarve-DotNet** | .NET development environment | Portable .NET SDK and an optional project-oriented NuGet package cache |
</div>

The modules have distinct responsibilities, but they are designed to work together. EnCarve-Base supplies common environment loaders that expose selected toolchains and runtimes through a consistent terminal workflow. The loaders configure the relevant executable search paths and, where applicable, include and library paths.

The separation between modules is also a separation of concerns: a compiler toolchain is not the same thing as the shell and utilities used to launch it, and a Python distribution is not the same thing as the MSYS2 Python runtime. In particular, EnCarve-Python uses WinPython and is kept separate from MSYS2 Python.

## 2. Runtime Modules and Builders

A runtime module is the environment intended to be used after local deployment. A builder is the development and automation infrastructure that produces that runtime module.

Each of the five runtime modules has an independently maintained builder under `Builders/`. The builder resolves upstream assets, downloads and caches them, assembles the runtime in an isolated work area, applies the module-specific configuration, validates the result, and writes the completed output to a staging directory.

The build infrastructure is kept separate from the runtime payload. Build downloads, caches, logs, locks, and temporary work are maintained under `Build-Output`. A successful build is written to a timestamped staging directory. The original runtime source directory is not modified as part of that build process.

This distinction matters when reading the repository:

- `Builders/` describes how a module is produced.
- `EnCarve-Base/`, `EnCarve-MSYS2/`, `EnCarve-Python/`, `EnCarve-ToolChains/`, and `EnCarve-DotNet/` describe the runtime modules and their contents.
- `Packager/` covers optional local image-packaging workflows.
- `EnCarveLauncherBuilder/` covers the native launcher build.

The builder documentation and runtime documentation are complementary. Use the builder chapters when changing or reproducing a build, and the runtime chapters when configuring or using the resulting environment.

## 3. The Build Lifecycle

Although individual builders have module-specific implementation details, the general lifecycle follows the same sequence:

1. **Resolve inputs.** Determine the upstream assets and components required by the selected module and build mode.
2. **Acquire assets.** Download required upstream files and reuse eligible cached assets.
3. **Assemble in isolation.** Extract and configure the runtime in a dedicated work area rather than modifying the source installation.
4. **Integrate.** Apply module-specific configuration, environment integration, and compatibility steps required by that build mode.
5. **Validate.** Check the assembled runtime against the requirements for the selected mode.
6. **Record the result.** Generate build manifest and status information for the produced output.
7. **Stage the result.** Place the validated module output in a timestamped staging directory for subsequent local deployment, optional packaging, or inspection.

The staging boundary is important. A builder's successful completion produces a validated module output; local deployment and optional image packaging are subsequent concerns. Keeping these stages distinct makes it easier to inspect a build, identify where a failure occurred, and maintain modules independently.

## 4. Minimal and Full Build Modes

The module builders use **Minimal** mode by default. The `--full` option explicitly selects the additional package or toolchain workflow configured for that module.

The meaning of Full is module-specific. For example, it can enable the configured package inventory for MSYS2, additional Python packages, LLVM/Clang, or the .NET dependency workflow. It does not imply that every module installs the same type or quantity of software.

<div class="module-summary-table" markdown="1">

| Module | Minimal mode | Full mode |
|---|---|---|
| EnCarve-Base | Installs packages marked both enabled and required | Includes all enabled packages |
| EnCarve-MSYS2 | Creates and initializes a fresh MSYS2 UCRT64 environment and performs the documented system-update steps | Installs the configured package inventory and performs additional integration and validation |
| EnCarve-Python | Uses the matching WinPython `dot` distribution and upgrades pip | Uses the matching `slim` distribution, upgrades pip, and installs configured packages |
| EnCarve-ToolChains | Assembles MinGW-w64, portable MSVC, and Windows SDK | Adds LLVM/Clang |
| EnCarve-DotNet | Installs the .NET SDK and creates the NuGet directory layout without restoring packages | Runs the project dependency workflow and populates the portable NuGet package cache |
</div>

Use the module's own builder documentation for the exact commands, configuration, and validation criteria. The root project documentation provides the build order and command examples. The shared builder-host CPython runtime is bootstrapped automatically by the builders when needed; building EnCarve-Base first is not required solely to prepare this build-time Python environment.

## 5. Local Deployment and Optional Image Packaging

EnCarve follows a **source-first, locally built model**. The repository contains the builders, runtime configuration, launcher source, and optional packaging tools used to assemble the environment on the user's machine. Builders obtain required third-party components from their upstream sources and construct runtime modules locally.

EnCarve does not publish prebuilt runtime modules or ISO images as GitHub release downloads.

### 5.1 Path-Based Local Deployment

After building EnCarve-Base and any additional modules required, run:

```bat
Deploy.cmd
```

The deployment process selects the latest staged build containing each module payload directory. EnCarve-Base is required, while the other four modules are optional.

The deployment script validates the selected module payloads, copies the native launcher into the deployment directory, and generates `EnCarve-Modules.cmd`. This module map records the absolute paths of the selected staged module directories.

The resulting deployment directory is intentionally small:

```text
EnCarve/
├── EnCarve.exe
└── EnCarve-Modules.cmd
```

The large runtime modules remain in their timestamped staging directories. The launcher and environment loaders resolve their locations through the generated module map.

This is a **path-based, zero-copy deployment**. The deployment process does not copy the large runtime modules into the launcher directory and does not create directory junctions or symbolic links.

Because the generated module map contains absolute paths, the staging directories must remain at those locations while the deployment is in use. Run `Deploy.cmd` again after moving the repository, changing output locations, or rebuilding modules at new paths.

### 5.2 Optional Local ISO Packaging

The repository also contains an optional Packager workflow for creating ISO images from locally staged module payloads.

This workflow is independent of the normal path-based deployment process. It reads the staged module directories directly and creates local ISO images and Zstandard-compressed `.iso.zst` files using OSCDIMG and Zstandard.

The Packager selects the newest matching staging directory for each module. EnCarve-Base is required, and the remaining modules are optional. It also maintains incremental metadata and generates SHA-256 checksums for the resulting local packaging outputs.

The ISO-based workflow is retained for local use, testing, and personal archival. It is not a public runtime distribution mechanism, and the generated images are not published as GitHub release assets by EnCarve.

Creating local images does not change the licensing or usage conditions of the components they contain. Third-party software remains subject to its respective upstream licenses, terms, and applicable redistribution requirements.

See the Packager documentation for the complete packaging workflow, staged-build selection rules, incremental behaviour, and checksum generation.

### 5.3 Deployment and Packaging Are Independent

The two workflows consume the same staged module outputs but serve different purposes:

| Workflow | Purpose | Result |
|---|---|---|
| **Deploy** | Prepare a local, path-based EnCarve environment | Launcher and module map; runtime modules remain in staging |
| **Packager** | Create optional local images from staged module payloads | ISO and `.iso.zst` files with checksum information |

Neither workflow is required to publish or download prebuilt EnCarve runtime releases. Both operate on locally built module outputs.

## 6. Choosing a Reading Path

This manual is organized into six Parts. Each Part serves a different reader task:

| Part | Read it when you need to... |
|---|---|
| **Part I: EnCarve Overview** | Understand the project, its motivation, architecture, and overall workflow |
| **Part II: EnCarve Builders** | Configure, reproduce, troubleshoot, or extend module builds |
| **Part III: EnCarve Runtime Modules** | Understand the installed environments, their contents, and their evolution |
| **Part IV: EnCarve-Base Components** | Configure or investigate the shared utilities, terminals, tools, and environment loaders |
| **Part V: Local Packaging and Third-Party Notices** | Work with optional local image packaging and understand third-party licensing and notices |
| **Part VI: Documentation and Developer Tooling** | Work on the documentation pipeline and supporting developer tools |

For a first-time user, begin with the project README and then follow the relevant runtime module chapters. For someone building EnCarve from source, read the builder overview and the documentation for the module being built. For someone changing local deployment or image-packaging behaviour, consult the packaging and launcher chapters as well as the relevant builder documentation.

The module `Evolution.md` files provide historical context and explain how individual environments developed. They complement, but do not replace, the technical README files, which remain the primary references for current contents and usage.

## 7. Scope and Project Status

EnCarve currently targets Windows x64 and is in pre-alpha active development. Module contents, builder behaviour, deployment details, and launcher features may change between releases. The main branch may contain changes that are not yet reflected in the latest documentation PDF.

For exact package inventories, upstream versions, builder options, compatibility details, and module-specific procedures, use the corresponding technical chapters in this manual. This overview is intended to explain how those pieces fit together, not to replace their detailed specifications.
