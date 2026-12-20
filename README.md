# EnCarve

**Portable · Scientific · Development**

A Linux-inspired, modular Windows development environment for scientific computing, C/C++ development, Python, .NET, and general-purpose software engineering.

EnCarve brings together development tools, compilers, scientific libraries, programming environments, terminals, and command-line utilities into one portable and integrated environment.

EnCarve is a **source-first project**. This repository contains the builders, runtime configuration, launcher source, and optional packaging tools used to assemble the environment locally. Builders obtain required third-party components from their upstream sources and construct runtime modules on the user's machine. **EnCarve does not publish prebuilt runtime module bundles or ISO images for download. Small project launcher and helper executables may be included where required.**

The runtime is organized into independently maintained modules. Each module can be built, validated, updated, and deployed separately, without maintaining one large monolithic installation.

> **Project status: Alpha / Active Development**
>
> EnCarve is actively evolving. Module contents, builder behaviour, deployment details, and launcher features may change as development continues.
>
> Currently targeting **Windows x64**.


<section class="encarve-home-hero" markdown="1">

**A modular Windows development environment**

Build a portable, Linux-inspired workspace for scientific computing, C/C++, Python, .NET, and multiple native toolchains. EnCarve assembles independently maintained components locally, then brings them together through shared environment loaders and one launcher.

[![Get started](https://img.shields.io/badge/Get_Started-1976D2?style=for-the-badge)](GETTING-STARTED.md)
[![Explore the architecture](https://img.shields.io/badge/Explore_the_Architecture-455A64?style=for-the-badge)](tools/docs/EnCarve-Technical-Overview.md)
[![PDF Reference Manual](https://img.shields.io/badge/PDF_Reference_Manual-B71C1C?style=for-the-badge)](https://harshn05.github.io/EnCarve/pdf/EnCarve-Documentation.pdf)

</section>

<section class="encarve-architecture-preview" markdown="1">

### Five independent modules. One integrated workflow.

![EnCarve source-first modular architecture: independent builders produce staged runtime modules for local deployment or optional local image packaging](tools/docs/assets/encarve-architecture.svg)

</section>

---

## The Meaning Behind EnCarve

The name **EnCarve** is derived from *Environment Carving*.

The idea reflects the central philosophy behind the project: transforming a collection of independent software components into a carefully structured and integrated development environment.

Modern development environments are rarely built from a single tool. They bring together compilers, libraries, interpreters, package managers, build systems, utilities, and supporting applications, each evolving independently.

EnCarve approaches this complexity through a process of deliberate selection, configuration, integration, and validation.

Much like carving transforms raw material into a carefully shaped form, EnCarve takes upstream software components and shapes them into a cohesive, portable, and modular development environment.

The name therefore represents more than the assembly of software packages. It represents an engineering approach built around **precision, modularity, integration, and consistency**.


## Quick Start

EnCarve is built locally from this source repository. There are no prebuilt runtime bundles or public binary releases to download.

The recommended starter configuration consists of **EnCarve-Base (Minimal) + EnCarve-MSYS2 (Minimal) + EnCarve-Python (Minimal)**. Together, these modules provide the common Base environment, MSYS2 shell and `pacman` package manager, and a dedicated WinPython runtime with `pip`.

**Start here:**

- [EnCarve First-Run Guide](GETTING-STARTED.md) — step-by-step instructions for building, deploying, launching, and checking the recommended three-module environment.
- [First-Run Verification Record](tools/docs/FIRST-RUN-VERIFICATION.md) — the 21 December 2026 updated PASS record for the five-module Minimal profile, including the original module-level evidence, the subsequent Build-All orchestration rerun, and evidence limitations.
- [EnCarve Command Reference](COMMAND-REFERENCE.md) — builder, deployment, packaging, testing, and documentation commands.

### Recommended Minimal starter configuration

On a fresh Windows x64 checkout, install 7-Zip and make sure `7z.exe` is available on `PATH` (or place `7z.exe` and `7z.dll` in `EnCarve-Base\_Tools\`). The Base Minimal build needs it to extract selected MSYS2 utility packages.

The builders bootstrap their shared build-time CPython runtime automatically. A separate system Python installation is not required.

Run the following from Command Prompt:

```bat
git clone https://github.com/harshn05/EnCarve.git
cd EnCarve

Builders\EnCarve-Base\Build\Build.cmd build
Builders\EnCarve-MSYS2\Build\Build.cmd build
Builders\EnCarve-Python\Build\Build.cmd build

Deploy.cmd
EnCarve\EnCarve.exe
```

In the launched EnCarve terminal, verify the MSYS2 environment:

```bash
pacman --version
```

Use **Alt+P** to activate Python, then verify the dedicated Python runtime:

```bat
python --version
python -m pip --version
where python
python -c "import sys; print(sys.executable)"
```

The Python interpreter should resolve inside the staged EnCarve-Python module, rather than the shared build-time CPython runtime.

For the complete procedure, including deployment checks and troubleshooting, follow the [First-Run Guide](GETTING-STARTED.md).

**Prefer a single command?** Run `Build-All.cmd --starter` to build and deploy the recommended Base + MSYS2 + Python Starter Pack. For Full builds, optional packaging, and repeat packaging from existing staging, see the [Build-All Orchestrator reference](COMMAND-REFERENCE.md#build-all-orchestrator).

### Recorded Minimal build measurements

The following approximate measurements are recorded for the Minimal builds:

| Module | Approx. build time | Approx. reported size |
|---|---:|---:|
| EnCarve-Base | 1 min | 327 MB |
| EnCarve-MSYS2 | 2.5 min | 252 MB |
| EnCarve-Python | 1 min | 75 MB |
| **Recommended starter set** | **4.5 min** | **Approx. 654 MB** |

These totals are arithmetic sums of the individual module measurements. They are not measured combined deployment footprints, download sizes, or guarantees of actual build time.

The original 20 December 2026 verification documented a successful build and integrated deployment of all five Minimal modules. The 21 December 2026 addendum records a successful rerun of the default `Build-All.cmd` orchestration workflow. The recorded build times and sizes remain approximate module-level figures; their totals are arithmetic sums, not measurements of a combined deployment footprint. The original run used available local caches and does not establish fully offline build capability.

See the [First-Run Verification Record](tools/docs/FIRST-RUN-VERIFICATION.md) for the build IDs, builder validation results, runtime checks, operator-attested sample-program testing, and evidence limitations.

---

## The Story Behind EnCarve

EnCarve did not begin as a project to build a portable Windows development environment. Its origins go back to my personal development workflow and the practical requirements of my PhD research.

### 1. A Linux Guy on Windows: The Beginning

I have always been a Linux person.

I enjoy the Linux way of working: terminals, command-line utilities, shell-based workflows, keyboard-driven tools, and the flexibility of a development environment where most things are accessible directly from the command line.

However, Windows was also an important part of my research and development workflow. I wanted to use Windows without giving up the development experience I was accustomed to on Linux.

That meant finding suitable terminals, collecting useful command-line tools, configuring shells, organizing portable applications, and writing scripts to make everything work together.

This is how **EnCarve-Base** began.

Initially, it was only a small collection of terminals and useful utilities. Over more than a decade of manual setup, experimentation, and continuous use, the collection gradually expanded. The directory layout changed considerably, and more tools were incorporated as new requirements emerged.

EnCarve-Base is the result of that long process.

### 2. Research and the Emergence of Specialized Environments

During my PhD, I developed **EvoSim**, a computational materials science software project focused on the mathematical modelling of microstructure and microtexture evolution.

Developing EvoSim involved extensive use of C++, Python, scientific libraries, numerical methods, visualization tools, and different development technologies. Working on the project gave me practical experience with different programming languages, compilers, libraries, and development ecosystems.

Two specialized environments emerged from these requirements.

**EnCarve-MSYS2**

The computational requirements of EvoSim created a need for a substantial C++ development environment on Windows. I wanted GCC, Fortran, OpenMP, scientific libraries, visualization frameworks, Qt, and the broader GNU development ecosystem.

MSYS2 UCRT64 provided a suitable foundation. What started as a manually configured MSYS2 installation gradually grew into a scientific computing and C/C++ development environment.

**EnCarve-Python**

Python was another important part of my EvoSim and research workflow. I needed a dedicated environment for scientific visualization, experimentation, scripting, application development, and documentation.

WinPython provided a portable foundation for this purpose. I deliberately kept it separate from MSYS2 Python to avoid mixing interpreters and package environments.

### 3. Expanding the Native Development Ecosystem

As development requirements expanded, I wanted access to multiple native compiler toolchains.

GCC and the MinGW-w64 ecosystem were useful, but I also wanted independent access to LLVM/Clang and Microsoft Visual C++.

This led to **EnCarve-ToolChains**, bringing together LLVM/Clang, MinGW-w64, portable MSVC, and the Windows SDK. The intention was to make different native development environments available through a common set of EnCarve environment loaders.

### 4. The Latest Addition: EnCarve-DotNet

**EnCarve-DotNet is my most recent addition to the EnCarve environment.**

It emerged from my work on [MicrostructureStudio](https://github.com/harshn05/MicrostructureStudio), an application built around an Avalonia/.NET interface and a native C++ core.

The requirement was to have a portable .NET SDK and a NuGet dependency environment that could live alongside the rest of EnCarve.

The initial setup was manual: extract the official .NET SDK binary distribution and let normal project compilation populate a portable NuGet package cache. The important part was keeping the SDK and the project's dependencies together, making it possible to build MicrostructureStudio without repeatedly downloading packages.

This later evolved into a dedicated builder with two build modes: a minimal SDK-only build and an optional full dependency workflow that restores project dependencies and maintains the portable NuGet package cache.

A particularly useful milestone was successfully building and running MicrostructureStudio with the internet deliberately disconnected.

### 5. From Individual Environments to EnCarve

For years, these environments evolved independently in response to practical requirements. Eventually, it made sense to bring them together into a coherent modular architecture.

The objective became larger than simply collecting software:

- Maintain independent development environments.
- Preserve custom terminal and shell configurations.
- Automate installation and maintenance.
- Keep build-time infrastructure separate from runtime payloads.
- Make builds consistent and verifiable.
- Assemble and use the complete environment locally without requiring system-wide installations.

The EnCarve Builder system and native launcher were developed as part of this effort. The result is the current modular EnCarve architecture.

For the detailed history of each module, see its individual **Evolution.md**.

---

## Why EnCarve?

Windows already has several capable tools for installing software and setting up development environments. EnCarve is not an attempt to replace them. It addresses a different layer of the problem: **integrating independently maintained development environments into one coherent, locally assembled and consistently configured workflow.**

A developer may use WinGet to install applications, Scoop or Chocolatey to manage command-line tools, MSYS2 to maintain a GNU toolchain and its packages, WinPython for a portable Python distribution, and the official .NET SDK with NuGet for .NET development. Each serves a useful purpose, but each has its own installation model, directory structure, configuration conventions, environment variables, and lifecycle.

The practical challenge is making these separate environments work together without turning them into one tightly coupled installation or losing the ability to maintain them independently.

### The integration problem

A multi-toolchain Windows development setup often involves more than downloading and installing individual applications:

- **Environment composition:** deciding which toolchains, interpreters, libraries, terminals, and utilities belong together.
- **Configuration consistency:** maintaining paths, environment variables, shell settings, and activation scripts across different tools.
- **Isolation:** keeping distinct compiler and Python environments separate while making deliberate combinations available when needed.
- **Lifecycle management:** building, validating, updating, and staging components independently.
- **Reproducibility and traceability:** recording what a builder assembled and which upstream components were used.
- **Usability:** providing a common entry point to the environments that are actually present.

These concerns are related, but they are not all package-management problems. Installing a compiler does not automatically configure every terminal, Python interpreter, library path, and project workflow that may depend on it.

### What EnCarve adds

EnCarve provides an integration and assembly layer around the upstream tools:

- **Independently maintained runtime modules:** Base, MSYS2, Python, ToolChains, and DotNet have separate builders and can be built and deployed independently.
- **Local builders:** obtain upstream components, assemble selected configurations, validate outputs, and produce staged modules on the user's machine.
- **Portable configurations:** keep supported runtime distributions and their EnCarve configuration together, while respecting the requirements and limitations of each upstream component.
- **Shared environment loaders:** configure paths and environment variables to expose selected toolchains and deliberate combinations of environments.
- **Common launcher:** provide one entry point to the terminal environments supported by the modules available in a local deployment.
- **Build/runtime separation:** keep build-time infrastructure, downloads, caches, logs, and staging work separate from the runtime payloads.
- **Manifests and validation:** record build information and validation results for the resulting modules where supported.

The builders remain independent. EnCarve coordinates their outputs and provides the integration needed to use them together; it does not turn the individual upstream ecosystems into a single package manager.

### How EnCarve relates to existing tools

| Tool | Its primary role | What EnCarve does alongside it |
|---|---|---|
| **WinGet** | Windows package manager for installing and upgrading applications and packages from configured sources. | EnCarve builders assemble selected development runtimes and configure how those environments are used together. WinGet remains useful for installing host applications and prerequisites. |
| **Scoop** | Command-line installer and package manager focused on user-level application installation and management. | EnCarve provides module-level build, staging, validation, environment integration, and a common launcher. Scoop remains useful for managing applications it supports. |
| **Chocolatey** | Windows software/package management, commonly used for application installation and automation. | EnCarve focuses on assembling and integrating its development modules rather than replacing Chocolatey's package-management workflow. |
| **MSYS2** | A Unix-like development environment for Windows, with terminals, toolchains, libraries, and the `pacman` package manager. | EnCarve-MSYS2 supplies a selected MSYS2-based runtime configuration and integrates it with other EnCarve environments. MSYS2 and `pacman` remain responsible for their own package ecosystem. |
| **WinPython** | A portable Python distribution for Windows, including Python environments and associated tools. | EnCarve-Python builds and configures a selected WinPython distribution and provides integration through EnCarve environment loaders. Python package installation remains a Python/`pip` responsibility. |
| **.NET SDK** | Microsoft's development tools for building .NET applications, with NuGet handling project dependencies. | EnCarve-DotNet assembles the SDK and configures a portable NuGet package-cache workflow. The SDK and NuGet retain their normal responsibilities. |

These tools are not direct substitutes for one another, and the table is not a feature or performance ranking. They operate at different layers and can be used together.

**EnCarve does not replace WinGet, Scoop, Chocolatey, MSYS2, WinPython, `pip`, the .NET SDK, or NuGet.** It does not claim ownership of their package repositories or replace their update mechanisms. It adds a project-level way to assemble selected development environments locally, preserve their configurations, connect them through shared loaders, and launch them consistently.

### Who may find EnCarve useful?

EnCarve is intended for developers who need several Windows development ecosystems side by side, particularly when they work with combinations such as C/C++, GNU and Microsoft toolchains, scientific libraries, Python, and .NET.

It may be useful when a developer wants to:

- Maintain more than one native compiler toolchain.
- Keep MSYS2 Python separate from a dedicated WinPython distribution.
- Combine selected Python and compiler environments deliberately.
- Rebuild and validate modules from upstream sources on the local machine.
- Keep development runtimes and their configuration organized without requiring one monolithic installation.

EnCarve is still alpha. Its module coverage, automation, validation, and documentation continue to evolve. It is not presented as a universal replacement for conventional Windows package managers or as a guarantee that every upstream component is fully relocatable.

---

## What EnCarve Provides

- **Modular development environments:** Base utilities, MSYS2, WinPython, compiler toolchains, and .NET SDK.
- **Scientific computing:** Libraries and tools including CMake, Qt, VTK, ITK, Armadillo, OpenCV, Eigen, and related packages.
- **Multiple native toolchains:** MSYS2 UCRT64, MinGW-w64, MSVC, and LLVM/Clang.
- **Python integration:** Dedicated WinPython environment, kept separate from MSYS2 Python.
- **.NET integration:** Portable .NET SDK with a project-oriented NuGet package cache.
- **Multiple terminals:** Windows Terminal, ConEmu, and Alacritty with Zellij.
- **Developer utilities:** Git, CMake, Ninja, editors, code-analysis tools, documentation tools, and command-line utilities.
- **Native launcher:** Lightweight C++ Win32 executable with terminal launcher scripts and icon embedded as resources.
- **Independent builders:** Separate build, staging, validation, and maintenance workflows for each runtime module.

The exact tools and package versions depend on the selected module build mode. Every completed builder output includes a manifest describing the resulting payload.

---

## Architecture

EnCarve separates its runtime modules from the infrastructure used to build them.

### Runtime modules

<div class="module-summary-table">
<table>
<thead>
<tr>
<th>Module</th>
<th>Purpose</th>
<th>Origin / Background</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong>EnCarve-Base</strong></td>
<td>Shared terminals, utilities, configurations, environment loaders, and workflow helpers</td>
<td>More than a decade of personal manual development environment setup</td>
</tr>
<tr>
<td><strong>EnCarve-MSYS2</strong></td>
<td>MSYS2 UCRT64, GNU toolchain, and scientific/development packages</td>
<td>C++ and scientific computing requirements during EvoSim development</td>
</tr>
<tr>
<td><strong>EnCarve-Python</strong></td>
<td>Dedicated WinPython distribution and scientific Python packages</td>
<td>Python requirements from EvoSim and the research workflow</td>
</tr>
<tr>
<td><strong>EnCarve-ToolChains</strong></td>
<td>LLVM/Clang, MinGW-w64, portable MSVC, and Windows SDK</td>
<td>Expansion towards multiple independently accessible native toolchains</td>
</tr>
<tr>
<td><strong>EnCarve-DotNet</strong></td>
<td>Portable .NET SDK and NuGet dependency environment</td>
<td>Recent addition, developed primarily for MicrostructureStudio</td>
</tr>
</tbody>
</table>
</div>
All five modules have independent builders maintained under the `Builders/` directory.

### Module documentation

Each module has two documentation layers:

| File | Purpose |
|---|---|
| `README.md` | What the module contains, technical details, setup, and usage instructions |
| `Evolution.md` | Origin, historical development, practical experiences, and important design decisions |

Read the individual module histories:

- [EnCarve-Base Evolution](EnCarve-Base/Evolution.md)
- [EnCarve-MSYS2 Evolution](EnCarve-MSYS2/Evolution.md)
- [EnCarve-Python Evolution](EnCarve-Python/Evolution.md)
- [EnCarve-ToolChains Evolution](EnCarve-ToolChains/Evolution.md)
- [EnCarve-DotNet Evolution](EnCarve-DotNet/Evolution.md)

Technical module documentation:

- [EnCarve-Base](EnCarve-Base/README.md)
- [EnCarve-MSYS2](EnCarve-MSYS2/README.md)
- [EnCarve-Python](EnCarve-Python/README.md)
- [EnCarve-ToolChains](EnCarve-ToolChains/README.md)
- [EnCarve-DotNet](EnCarve-DotNet/README.md)

---

## Development Environments

EnCarve-Base provides common environment loaders that integrate the independent modules.

The launcher makes the following environments available, depending on the modules present:

| Environment | Description |
|---|---|
| MSYS2 | MSYS2 UCRT64 shell |
| Python | Dedicated WinPython environment |
| MinGW | MinGW-w64 GCC |
| MSVC | Microsoft C/C++ toolchain |
| ClangMinGW | Clang targeting MinGW |
| ClangMSVC | Clang targeting MSVC |
| Python + MSYS2 | WinPython integrated with MSYS2 |
| Python + MinGW | WinPython integrated with MinGW |
| Python + MSVC | WinPython integrated with MSVC |
| Python + ClangMinGW | WinPython integrated with Clang/MinGW |
| Python + ClangMSVC | WinPython integrated with Clang/MSVC |

The loaders configure the appropriate environment variables, include/library paths, and executable search paths.

The .NET environment can also be initialized from an open EnCarve terminal:

```bat
call "%ENCARVE_BASE%\_Toolchains\loadenv_DotNet.cmd"
```

---

## Getting Started

EnCarve is built locally from this source repository. There are no prebuilt runtime bundles or public binary releases to download.

For a complete first-run walkthrough using the Minimal EnCarve-Base, EnCarve-MSYS2, and EnCarve-Python builds, see the **[EnCarve First-Run Guide](GETTING-STARTED.md)**.

### 1. Get the source

Clone the repository:

```bat
git clone https://github.com/harshn05/EnCarve.git
cd EnCarve
```

Use a Windows x64 machine with internet access. The builders download required upstream components and assemble the selected modules locally.

### 2. Build the runtime modules

Each runtime module has an independent builder. All five builders use Minimal mode by default. Build EnCarve-Base and whichever additional modules you need.

For example, to build Base:

```bat
Builders\EnCarve-Base\Build\Build.cmd plan
Builders\EnCarve-Base\Build\Build.cmd build
```

To build the other modules, use their corresponding commands in [Build from Source](#build-from-source).

### 3. Deploy the local environment

After building EnCarve-Base and any optional modules you want to use, run:

```bat
Deploy.cmd
```

This creates a small local launcher directory and a module map pointing to the staged module payloads. See [Deploy the Staged Modules](#deploy-the-staged-modules) for details.

### 4. Launch EnCarve

Run the generated `EnCarve/EnCarve.exe` and choose a terminal environment supported by the modules you built.

### Choose a terminal

| Option | Terminal |
|---|---|
| 1 | Windows Terminal |
| 2 | ConEmu |
| 3 | Alacritty + Zellij |
| Q | Exit |

Windows Terminal is selected automatically if no selection is made within three seconds.

---

## Build from Source

EnCarve has independent builders for its five runtime modules.

### Build modes: Minimal and Full

**All five module builders use Minimal mode by default.** The `--full` flag explicitly opts into the complete package or toolchain workflow configured for that module.

<div class="module-summary-table">
<table>
<thead>
<tr>
<th>Module</th>
<th>Default / Minimal</th>
<th>Full (<code>--full</code>)</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong>EnCarve-Base</strong></td>
<td>Installs packages marked both enabled and required</td>
<td>Includes all enabled packages</td>
</tr>
<tr>
<td><strong>EnCarve-MSYS2</strong></td>
<td>Fresh MSYS2 installation, initialization, <code>/etc/profile</code> setup, and two system-update passes</td>
<td>Installs the configured package inventory and performs the additional full-mode integration and validation steps</td>
</tr>
<tr>
<td><strong>EnCarve-Python</strong></td>
<td>Matching WinPython <code>dot</code> distribution and pip upgrade; no additional pip packages</td>
<td>Matching WinPython <code>slim</code> distribution, pip upgrade, and configured pip packages</td>
</tr>
<tr>
<td><strong>EnCarve-ToolChains</strong></td>
<td>MinGW-w64, portable MSVC, and Windows SDK</td>
<td>Adds LLVM/Clang</td>
</tr>
<tr>
<td><strong>EnCarve-DotNet</strong></td>
<td>.NET SDK only; creates the NuGet directory layout without restoring or installing NuGet packages</td>
<td>Runs the project dependency workflow and populates the portable NuGet package cache</td>
</tr>
</tbody>
</table>
</div>

The meaning of **Full** is module-specific. It enables the additional components and operations defined by that module's builder; it does not mean that every module installs the same type or quantity of software.

Build commands without `--full` always select Minimal mode. Add `--full` to both `plan` and `build` when you want to preview and produce the full module.

### Requirements

- Windows x64.
- Internet connectivity for upstream downloads and package installation.
- Sufficient free disk space for downloads, extraction, caches, temporary work, staging, and completed modules.
- PowerShell for deployment and packaging.
- MSVC Build Tools and Windows SDK only when rebuilding the native launcher.

All five builders use the same builder-host CPython runtime at `Builders/EnCarve-Base/Build/runtime`. Each builder's `Build.cmd` checks for this runtime and automatically invokes the EnCarve-Base bootstrap when it is missing or invalid. A fresh checkout therefore does not require a preinstalled system Python, and you do not need to run the EnCarve-Base Builder first solely to prepare Python. The bootstrap downloads the official CPython 3.14.11 embeddable AMD64 archive, verifies its SHA-256, extracts and smoke-tests it, and installs it under the Base builder directory. This is build-time infrastructure only and is never copied into the EnCarve-Base runtime module.

The bootstrap uses Windows-provided command-line tools (`curl.exe`, `certutil.exe`, and `%SystemRoot%\System32\tar.exe`) and internet access. The shared interpreter is independent of the Python version selected for the EnCarve-Python runtime. In particular, the EnCarve-Python Builder derives its target Python version from the current MSYS2 UCRT64 Python package and selects a compatible stable WinPython release.

### 1. Build EnCarve-Base

The Base builder also bootstraps the shared CPython runtime automatically when needed. You can run it first if you want to build the Base runtime module or prepare its optional portable utilities, but it is not a prerequisite for invoking another builder. A **Full** Base build installs the configured optional portable utilities, including 7-Zip and Zstandard, under `EnCarve-Base/_Tools`. The default Minimal build does not install these optional packages.

```bat
Builders\EnCarve-Base\Build\Build.cmd plan
Builders\EnCarve-Base\Build\Build.cmd build

Builders\EnCarve-Base\Build\Build.cmd plan --full
Builders\EnCarve-Base\Build\Build.cmd build --full
```

The default build installs packages marked both enabled and required in the package configuration. Use `--full` to include every enabled package.

### 2. Build EnCarve-MSYS2

```bat
Builders\EnCarve-MSYS2\Build\Build.cmd plan
Builders\EnCarve-MSYS2\Build\Build.cmd build

Builders\EnCarve-MSYS2\Build\Build.cmd plan --full
Builders\EnCarve-MSYS2\Build\Build.cmd build --full
```

The default build creates a fresh MSYS2 UCRT64 installation, initializes it, configures `/etc/profile`, and performs two system-update passes. It does not install the configured development package inventory.

Full mode installs the configured package inventory and performs the additional integration and validation steps, including the documented ITK/HDF5 compatibility patches and MINC2 runtime DLL placement.

The pacman package archive cache is retained separately to allow reuse across builds when package versions match.

### 3. Build EnCarve-Python

```bat
Builders\EnCarve-Python\Build\Build.cmd plan
Builders\EnCarve-Python\Build\Build.cmd build

Builders\EnCarve-Python\Build\Build.cmd plan --full
Builders\EnCarve-Python\Build\Build.cmd build --full
```

The builder discovers a compatible stable WinPython release and verifies its SHA-256 checksum.

The default build selects the matching WinPython `dot` archive and upgrades pip without installing additional pip packages. Full mode selects the matching `slim` archive, upgrades pip, and installs the configured packages.

It does not use MSYS2 Python for package installation.

### 4. Build EnCarve-ToolChains

```bat
Builders\EnCarve-ToolChains\Build\Build.cmd plan
Builders\EnCarve-ToolChains\Build\Build.cmd build

Builders\EnCarve-ToolChains\Build\Build.cmd plan --full
Builders\EnCarve-ToolChains\Build\Build.cmd build --full
```

The default build assembles MinGW-w64 UCRT and portable MSVC with the Windows SDK. LLVM/Clang discovery, download, extraction, and validation are skipped in Minimal mode.

Full mode additionally discovers and installs LLVM/Clang. Upstream release archives are checksum-verified before extraction.

The builder retains the upstream interactive Microsoft license prompt by default. An authorized operator who has reviewed the applicable terms can explicitly opt into unattended acceptance:

```bat
Builders\EnCarve-ToolChains\Build\Build.cmd build --accept-msvc-license
```

To include LLVM/Clang as well:

```bat
Builders\EnCarve-ToolChains\Build\Build.cmd build --full --accept-msvc-license
```

This option should only be used when the operator is authorized to accept the applicable Microsoft terms. See the [ToolChains documentation](EnCarve-ToolChains/README.md) and [Builder documentation](Builders/EnCarve-ToolChains/README.md).

### 5. Build EnCarve-DotNet

```bat
Builders\EnCarve-DotNet\Build\Build.cmd plan
Builders\EnCarve-DotNet\Build\Build.cmd build

Builders\EnCarve-DotNet\Build\Build.cmd plan --full
Builders\EnCarve-DotNet\Build\Build.cmd build --full
```

The builder derives the .NET SDK release channel from the MicrostructureStudio project target framework and selects the latest stable compatible SDK.

The default build installs only the .NET SDK. It creates the portable NuGet directory layout and configures the expected paths, but does not restore projects, update dependencies, or install NuGet packages. `NuGet/Packages` remains empty.

Full mode performs the baseline and latest-stable dependency workflow and populates the portable NuGet package cache. It prefers a sibling local MicrostructureStudio checkout; the project file can also be selected explicitly with `--project-file`.


### Build with the top-level orchestrator

`Build-All.cmd` coordinates module builds, deployment, and optional local image packaging. It is intended for repeatable repository-level workflows; individual module builders remain available when a module needs to be built or validated independently.

```bat
:: Build every available module in Minimal mode, then deploy
Build-All.cmd

:: Build the recommended Starter Pack (Base + MSYS2 + Python), then deploy
Build-All.cmd --starter

:: Build the Starter Pack in Full mode
Build-All.cmd --starter --full

:: Build all available modules, deploy, and create local ISO/Zstandard images
Build-All.cmd --package

:: Build and package only the recommended Starter Pack
Build-All.cmd --starter --package

:: Repackage existing staging without rebuilding or deploying
Build-All.cmd --package-only

:: Repackage only the existing Starter Pack staging
Build-All.cmd --starter --package-only
```

EnCarve-Base is mandatory for every build. In the general workflow, unavailable optional module builders are skipped; an available builder that fails stops the workflow. Starter mode requires the Base, MSYS2, and Python builders and scopes deployment/packaging to those three modules. Packaging is opt-in. For the complete option matrix, prerequisites, selection rules, and failure behaviour, see the [Build-All Orchestrator reference](COMMAND-REFERENCE.md#build-all-orchestrator).

### Builder documentation

Each builder has its own documentation covering configuration, requirements, commands, output layout, validation, and tests:

- [EnCarve-Base Builder](Builders/EnCarve-Base/README.md)
- [EnCarve-MSYS2 Builder](Builders/EnCarve-MSYS2/README.md)
- [EnCarve-Python Builder](Builders/EnCarve-Python/README.md)
- [EnCarve-ToolChains Builder](Builders/EnCarve-ToolChains/README.md)
- [EnCarve-DotNet Builder](Builders/EnCarve-DotNet/README.md)

### Builder tests

Run the unit tests independently:

```bat
python -m unittest discover -s Builders\EnCarve-Base\Build\tests -v
python -m unittest discover -s Builders\EnCarve-MSYS2\Build\tests -v
python -m unittest discover -s Builders\EnCarve-Python\Build\tests -v
python -m unittest discover -s Builders\EnCarve-ToolChains\Build\tests -v
python -m unittest discover -s Builders\EnCarve-DotNet\Build\tests -v
```

Unit tests validate builder logic. They do not replace complete Windows builds, runtime checks, or compiler smoke tests.

---

## Builder Architecture

The build infrastructure is deliberately kept separate from runtime modules.

A successful build is finalized in a timestamped staging directory under `Build-Output/Staging`.

For example:

```text
Build-Output/
└── Staging/
    └── EnCarve-Base-<timestamp>/
        ├── Build-Status.json
        └── EnCarve-Base/
            └── Build-Manifest.json
```

Builds also maintain module-specific downloads, caches, logs, locks, and temporary work directories under `Build-Output`.

The original runtime source directory is not modified during a build.

The general build lifecycle is:

1. Resolve the upstream assets and components required by the selected build mode.
2. Download and cache the required assets.
3. Extract and assemble the runtime in an isolated work area.
4. Apply module-specific configuration and integration steps required by that mode.
5. Validate the resulting runtime against the selected mode's requirements.
6. Generate the build manifest and status information.
7. Finalize the validated result in a timestamped staging directory.

Each module has its own implementation and validation rules. Minimal and Full builds may have different payloads and validation requirements.

`Build-Manifest.json` records relevant information about the resulting module, including package versions, upstream sources, checksums, selected build mode, and validation results where supported.

---

## Deploy the Staged Modules

After building `EnCarve-Base` and any optional modules you want to use, run:

```bat
Deploy.cmd
```

This invokes `Deploy.PS1`, which:

1. Selects the latest staged build containing each module's payload directory.
2. Requires `EnCarve-Base` and treats `EnCarve-MSYS2`, `EnCarve-Python`, `EnCarve-ToolChains`, and `EnCarve-DotNet` as optional.
3. Validates the selected module payloads and required files for every module that is present.
4. Copies `EnCarveLauncherBuilder/EnCarve.exe` into the deployment directory.
5. Generates `EnCarve/EnCarve-Modules.cmd` with the absolute paths of all five module slots. Missing optional modules receive empty paths.

The resulting local deployment is intentionally small:

```text
EnCarve/
├── EnCarve.exe
└── EnCarve-Modules.cmd
```

The large modules remain in their timestamped staging directories. The launcher and environment scripts resolve module locations through the generated module map.

This is a **path-based, zero-copy deployment**. It does not copy the modules into `EnCarve/`, and it does not create directory junctions or symbolic links.

**Important:** The generated module map contains absolute paths. Keep the staging directories at those locations while using this deployment. Run `Deploy.cmd` again after moving the repository, changing the output location, or rebuilding modules at new paths.

When the module map is absent, the launchers retain the traditional relative-directory and ISO discovery behaviour.

---

## Native Launcher

The EnCarve launcher is implemented in C++ using native Win32 APIs.

Its source and build files are maintained separately under:

```text
EnCarveLauncherBuilder/
├── EnCarveLauncher.cpp
├── EnCarveLauncher.rc
├── EnCarve.ico
├── EnCarve.cmd
├── EnCarve-ConEmu.cmd
├── EnCarve-Alacritty.cmd
├── EnCarve.exe
└── build-msvc.cmd
```

Open an x64 MSVC Developer Command Prompt and run:

```bat
cd EnCarveLauncherBuilder
build-msvc.cmd
```

The build requires `cl.exe`, `link.exe`, and `rc.exe`.

The launcher embeds the terminal launcher scripts and application icon as resources. The scripts are extracted beside the executable when it starts.

The generated executable remains in `EnCarveLauncherBuilder/EnCarve.exe`. Deployment copies it into the generated `EnCarve/` directory.

See [EnCarveLauncherBuilder](EnCarveLauncherBuilder/README.md) for further details.

---

## Optional Local ISO Packaging

The Packager is an optional local utility for creating ISO images from locally staged module payloads. It is separate from the normal path-based deployment workflow.

**EnCarve does not publish these images as GitHub release assets.** The packaging workflow is retained for local use, testing, and personal archival. Creating an image does not grant permission to redistribute its contents. Any use or redistribution of third-party components remains subject to their upstream terms.

The Packager reads the timestamped module builds directly from `Build-Output/Staging/`. It does not use the module paths generated by `Deploy.PS1`.

### Packaging inputs and staged build selection

For each module, the Packager selects the lexicographically newest staging directory whose name begins with the module name followed by a hyphen. It does not validate the timestamp or inspect the staging build status.

```text
Build-Output/
└── Staging/
    ├── EnCarve-Base-<timestamp>/
    │   ├── EnCarve-Base/
    │   └── Build-Status.json
    ├── EnCarve-MSYS2-<timestamp>/
    │   └── EnCarve-MSYS2/
    └── ...
```

The ISO source is the module payload directory inside the selected staging wrapper. Wrapper-level files such as `Build-Status.json` are not included in the image.

`EnCarve-Base` is required. The other four modules are optional:

- `EnCarve-MSYS2`
- `EnCarve-Python`
- `EnCarve-ToolChains`
- `EnCarve-DotNet`

If an optional module has no matching staging directory, it is skipped and any stale ISO, `.iso.zst`, and incremental manifest for that module are removed from the local packaging output. If the newest matching staging directory exists but its module payload directory is missing, the Packager skips that optional module (or fails for Base). It does not fall back to an older staging directory.

### Create local images

From the repository root, run:

```bat
Packager\bootstrap.py
```

The bootstrap prepares the packaging tools and launches the PowerShell packager. If the tools are already available, the lower-level wrapper can also be run directly:

```bat
Packager\mkisozst-oscdimg.cmd
```

The script creates an ISO and a Zstandard-compressed `.iso.zst` for each available module. It uses OSCDIMG and Zstandard. The packager uses metadata-based incremental change detection (relative paths, file sizes, and last-write times in UTC), not full content hashing.

### Checksums

The normal packaging script automatically generates `Packager/release/checksum.txt`. It includes SHA-256 checksums for `EnCarve.exe` and every module ISO and `.iso.zst` file present in the local output directory. Missing optional modules are omitted.

You do not need to run a separate checksum command after normal packaging. The standalone `Packager\checkgen.cmd` helper is retained for manual, legacy use and expects both ISO and `.iso.zst` files for all five modules to be present. It is not part of the normal optional-module packaging workflow.

The ISO and compressed image files are local packaging outputs. They are not published by this project as downloadable runtime releases. Keep the launcher alongside the images when testing the local image-based launcher workflow. `EnCarve-Base` is the launcher entry point and must be available.

**Deploy and Packager are independent workflows:** Deploy prepares a local path-based development environment; Packager creates local images directly from staged module payloads.

---

## Repository Layout

```text
EnCarve/
│
├── Builders/
│   ├── EnCarve-Base/Build/
│   ├── EnCarve-MSYS2/Build/
│   ├── EnCarve-Python/Build/
│   ├── EnCarve-ToolChains/Build/
│   └── EnCarve-DotNet/Build/
│
├── EnCarve-Base/
│   ├── README.md
│   └── Evolution.md
│
├── EnCarve-MSYS2/
│   ├── README.md
│   └── Evolution.md
│
├── EnCarve-Python/
│   ├── README.md
│   └── Evolution.md
│
├── EnCarve-ToolChains/
│   ├── README.md
│   └── Evolution.md
│
├── EnCarve-DotNet/
│   ├── README.md
│   └── Evolution.md
│
├── EnCarveLauncherBuilder/
│   ├── EnCarveLauncher.cpp
│   ├── EnCarveLauncher.rc
│   ├── EnCarve.ico
│   ├── EnCarve.cmd
│   ├── EnCarve-ConEmu.cmd
│   ├── EnCarve-Alacritty.cmd
│   ├── EnCarve.exe
│   └── build-msvc.cmd
│
├── Packager/
│   ├── README.md
│   ├── bootstrap.py
│   ├── checkgen.cmd
│   ├── mkisozst-oscdimg.cmd
│   └── mkisozst-oscdimg.ps1
│
├── Deploy.cmd
├── Deploy.PS1
└── LICENSE
```

The `Builders/` directory contains build-time infrastructure. The module directories contain runtime payloads and module-specific documentation/configuration. `EnCarveLauncherBuilder/` contains the native launcher source and build output. `Packager/` contains the optional local image-packaging scripts and bootstrap utility. External packaging tools are acquired separately and are not committed to the repository. Generated downloads, caches, logs, work directories, and staging outputs are kept under `Build-Output/` and are not part of the source repository.

---

## Design Principles

- **Independent modules:** Keep runtime environments separately maintainable.
- **Separation of concerns:** Keep build-time infrastructure outside runtime payloads.
- **Local portability:** Prefer portable upstream components and avoid unnecessary system-wide installation.
- **Verified downloads:** Use official upstream sources and verify archive checksums where available.
- **Persistent caches:** Reuse downloaded assets and package archives across builds.
- **Safe builds:** Never modify the original runtime source while preparing a staged result.
- **Validation before local use:** Validate staged outputs before deploying or packaging them locally.
- **Explicit integration:** Resolve module paths through generated configuration rather than copying large runtimes.
- **Practical evolution:** Preserve useful configurations and accumulated development experience while allowing individual modules to evolve.

---

## Known Limitations

- EnCarve is alpha and active development continues.
- Some upstream package sources are rolling releases, so different builds may contain different versions. Check each module's `Build-Manifest.json`.
- The .NET builder derives its SDK release channel from the current MicrostructureStudio project target framework.
- Path-based deployment depends on the absolute staging paths written into `EnCarve-Modules.cmd`.
- The optional ISO packager uses metadata-based change detection rather than content hashes.
- A source checkout alone is not a runnable environment. Build EnCarve-Base and the additional modules you need, then deploy them locally.
- Builders require internet access to obtain upstream components unless the required assets are already available in their caches.
- Unit-test success does not replace full runtime and application testing on Windows.
- Third-party components retain their own licensing, usage, and redistribution conditions. Building a component locally does not remove those conditions.

---

## Related Projects

- [EvoSim](https://github.com/harshn05) - Computational materials science research and software development background.
- [MicrostructureStudio](https://github.com/harshn05/MicrostructureStudio) - Avalonia/.NET application with a native C++ core.
- [cpldd](https://github.com/harshn05/cpldd) - Windows DLL dependency analysis and deployment utility.

---

## Contributing

Bug reports, suggestions, and contributions are welcome.

When reporting an issue, include:

- Windows version and architecture.
- Module build ID.
- Selected terminal and development environment.
- Local deployment mode: path-based deployment, extracted directory, or ISO.
- Relevant error messages, build logs, and the module's build manifest where applicable.

---

## License

The original work in this repository, including its project-authored source code, scripts, configuration, and documentation, is licensed under the [MIT License](LICENSE), unless a file or component states otherwise.

This MIT License does **not** relicense third-party software, upstream binaries, package contents, fonts, icons, or other externally sourced materials. Such components remain subject to their respective copyright notices, licenses, terms of use, and any applicable redistribution conditions. Their presence in a locally built module does not mean that they are covered by this repository's MIT License.

The builders obtain third-party components from their respective upstream sources. Users are responsible for reviewing and complying with the applicable terms when downloading, installing, using, or redistributing those components. In particular, review Microsoft's applicable terms before accepting and using the MSVC components.

---

## Author

[**Dr. Harsh Kumar Narula**](https://www.harshkumarnarula.com)

[GitHub](https://github.com/harshn05)

---

*EnCarve: One portable environment. Multiple development toolchains.*
