# EnCarve-Base

**The shared runtime foundation of the EnCarve environment.**

EnCarve-Base provides the common terminals, shell configuration, command-line utilities, environment loaders, and workflow helpers used across the independently maintained EnCarve modules.

Its history and the reasons behind its design are documented separately in [The Evolution of EnCarve-Base](Evolution.md). This README focuses on the current runtime module: what it contains, how its components are organized, and how the environment is activated.

## Role in the EnCarve Architecture

EnCarve-Base is the common integration layer for the modular EnCarve environment:

- **EnCarve-Base:** Shared utilities, terminal configurations, launcher integration, and environment loaders.
- **EnCarve-MSYS2:** MSYS2 UCRT64 development environment and packages.
- **EnCarve-Python:** Dedicated WinPython environment.
- **EnCarve-ToolChains:** Native compiler toolchains and associated development components.
- **EnCarve-DotNet:** Portable .NET SDK and NuGet dependency environment.

The modules are maintained independently. EnCarve-Base provides the common entry points and configuration that allow them to work together. The other modules are built separately and are located through the module map used by the local EnCarve deployment.

## Current Organization

The major components are organized as follows:

<div class="module-summary-table" markdown="1">

| Directory | Purpose |
|---|---|
| `_GNU_Utils` | Selected GNU-style utilities, including BusyBox and utilities sourced from MSYS2 |
| `_OhMyPosh` | Oh My Posh executable, themes, and associated fonts |
| `_Toolchains` | Environment loader scripts, helper programs, font loaders, and integration utilities |
| `_Tools` | Development applications, standalone command-line utilities, and lightweight command wrappers |
| `terminal` | Portable Windows Terminal configuration and settings |
| `conemu` | ConEmu distribution and customized configuration |
| `alacritty` | Alacritty and Zellij executables, configurations, layouts, and launch helpers |
| `clink` | Clink configuration and Oh My Posh integration |
</div>

### Terminals

The current module retains three terminal setups:

- **Windows Terminal:** Portable Windows Terminal with customized settings, fonts, and profiles.
- **ConEmu:** Customized terminal environment with its own configuration.
- **Alacritty + Zellij:** GPU-accelerated terminal emulator combined with Zellij for terminal multiplexing and workspace layouts.

Keeping multiple terminal options allows the environment to support different workflows.

### Shell Experience

Clink enhances the command-line experience for `cmd.exe`, while Oh My Posh provides a customizable prompt. Fonts and themes maintain a consistent visual experience across terminals.

### GNU Utilities

The `_GNU_Utils` directory contains selected utilities from BusyBox and the MSYS2 project. These provide useful command-line functionality without requiring a complete MSYS2 installation just to access a small set of utilities.

### Development Tools

The `_Tools` directory contains portable applications, command-line executables, and wrapper scripts for building, testing, code analysis, documentation, editing, searching, file management, compression, and general development.

Examples include CMake, Conan, Cppcheck, Doxygen, SWIG, Neovim, Helix, Visual Studio Code, ripgrep, fd, fzf, Yazi, Ninja, and other utilities. The wrapper scripts provide convenient command entry points without requiring every executable directory to be added individually to the system PATH.

### Environment Loaders

The `_Toolchains` directory contains scripts that initialize different development environments. These provide common entry points for MSVC, MinGW, Clang, Python, .NET, MSYS2, and other integrated environments.

The loaders also provide the integration layer between EnCarve-Base and the independently maintained EnCarve modules. They locate module directories through the active EnCarve module configuration and prepare the environment required by the selected toolchain or runtime.

## Portability and Environment Activation

EnCarve-Base is organized as a self-contained runtime module, with its tools, configurations, helper scripts, and supporting files maintained within its directory structure.

Rather than relying on every tool being installed system-wide or individually configured through Windows settings, EnCarve uses dedicated environment loaders to make the required tools available when needed.

The environment loaders:

- Locate the relevant EnCarve modules and their runtime directories.
- Configure environment variables such as `PATH`, compiler variables, and development include and library paths.
- Initialize the required compiler or language environment.
- Provide convenient entry points for activating different development workflows.

For example, the MSVC, MinGW, and Clang loaders initialize their respective compiler environments. The Python loader locates the EnCarve-Python module and configures the bundled WinPython environment.

These scripts configure the active command environment rather than using the Windows system-wide PATH as their primary configuration mechanism. This keeps environment activation tied to the development session in which it is needed.

The local deployment uses a generated `EnCarve-Modules.cmd` file to identify the selected staged module directories. The launcher and environment loaders use this module map to locate the separately built runtimes. Because the map contains paths to local staging directories, those directories must remain available at the recorded locations while the deployment is in use. Regenerate the deployment after moving or rebuilding modules at different paths.

The exact portability of an individual component still depends on its upstream distribution and runtime requirements. EnCarve keeps its own configuration and integration logic together while allowing independently maintained modules to be located through the EnCarve module structure.

## Builder and Maintenance

The EnCarve-Base Builder automates maintenance of the existing runtime module. It resolves configured packages, downloads and caches package archives, installs selected tools, preserves existing configurations, validates staged output, and generates a build manifest.

The builder supports two modes:

- **Minimal:** Installs packages configured as both enabled and required.
- **Full:** Installs all enabled packages, including optional development tools and the configured Visual Studio Code extension workflow.

Package selection is controlled by `Builders/EnCarve-Base/Build/config/packages.toml`. That file is the authoritative inventory for configured packages and their installation rules.

Build-time infrastructure is maintained separately from the runtime module. Builds use timestamped staging directories, leaving the original EnCarve-Base source directory untouched. The builder obtains third-party components from their upstream sources and assembles the selected package set locally.

A successful staged build includes a build manifest and generated third-party notices for builder-managed packages. These records describe the components and package results included in that particular build.

For package selection, prerequisites, commands, and build output, see the [EnCarve-Base Builder User Guide](../Builders/EnCarve-Base/README.md). Internal pipeline behaviour and implementation details are documented in the [Build Implementation Reference](../Builders/EnCarve-Base/Build/README.md).

## Design Characteristics

The current module reflects these practical design characteristics:

- **Linux-inspired workflow:** Terminal-oriented development and command-line productivity.
- **Windows compatibility:** Native Windows applications and toolchains where appropriate.
- **Portability:** Portable distributions and configurations that can live within the EnCarve environment.
- **Integration:** Independent tools work together through environment scripts, command wrappers, and consistent configurations.
- **Maintainability:** The builder system makes the accumulated runtime easier to update, validate, and reproduce locally.
- **Modularity:** Language runtimes and major compiler toolchains are maintained in separate modules rather than being embedded in Base.

EnCarve is a source-first project. Builders obtain required third-party components from upstream sources and assemble runtime modules locally. EnCarve does not publish prebuilt runtime binaries or ISO images for download. Components included in a local build remain subject to their respective upstream licenses and terms.

---

**EnCarve-Base**

Part of [EnCarve](https://github.com/harshn05/EnCarve).

[GitHub Repository](https://github.com/harshn05/EnCarve)
