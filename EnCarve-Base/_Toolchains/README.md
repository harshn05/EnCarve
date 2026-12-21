# EnCarve Toolchain Helpers

This directory contains helper scripts and utilities for initializing and managing EnCarve development environments.

## Contents

| Category | Files | Purpose |
|---|---|---|
| Compiler Environments | `loadenv_MSVC.cmd`, `loadenv_MinGW.cmd`, `loadenv_Clang.cmd`, `loadenv_ClangMSVC.cmd`, `loadenv_ClangMinGW.cmd` | Resolve and initialize compiler toolchains. |
| Runtime Environments | `loadenv_DotNet.cmd`, `loadenv_WinPython.cmd`, `login_MSYS2_UCRT64.bat` | Locate and initialize the corresponding development environments. |
| MSYS2 Integration | `msys2-profile.sh` | Configure the MSYS2 shell, build helpers, Python integration, and Oh My Posh initialization. |
| Font Support | `loadMesloFonts.cmd` | Install and register selected Meslo fonts for the current Windows user. |
| EnCarve Protocol | `RegisterEnCarveProtocol.cmd`, `EnCarveTaskLink.cmd` | Register and handle `encarve://` links for launching ConEmu tasks. |
| Compiler Diagnostics | `cl_color.exe`, `cl_color.cpp` | Colorize MSVC compiler diagnostics using ANSI escape sequences. |
| Utilities | `resolve_ToolChains.cmd` | Resolve the EnCarve-ToolChains module location. |
| Icons | `_icons/` | Original EnCarve icons used by toolchain environments and integrations. |
| Future / Experimental | `for_future/` | Retained loader experiments and implementation starting points intended for possible future integration. |

## Future and Experimental Loaders

The `for_future/` directory contains loader scripts that have been moved out of the active toolchain-helper directory because their implementations are currently incomplete, experimental, or not sufficiently validated for supported use.

These scripts are retained intentionally. Although they are not ready for general use, parts of their existing implementation and experimental work may provide a useful foundation for future development.

| Loader | Intended Purpose | Current Status |
|---|---|---|
| `loadenv_Common_Libs.cmd` | Configure common library paths, currently including an OpenBLAS setup experiment. | Experimental; not an active common-library loader. |
| `loadenv_MSVC_Libs.cmd` | Configure MSVC library environments, with initial Qt and Armadillo support. | Incomplete; not integrated into the active MSVC environment. |
| `loadenv_MinGW_Libs.cmd` | Configure MinGW library environments, with initial Qt, VTK, and Armadillo support. | Incomplete; not integrated into the active MinGW environment. |
| `loadenv_Linux.cmd` | Launch a Linux environment through WSL, currently targeting `openSUSE-Tumbleweed`. | Experimental; assumes that the specified WSL distribution is already registered. |
| `loadenv_VCPKG.cmd` | Locate a prospective EnCarve VCPKG module, validate its configuration, initialize MSVC, and set vcpkg defaults. | Experimental; not an active VCPKG integration. |

The presence of these scripts does not imply that the corresponding library environments, Linux integration, or VCPKG workflow are currently available or supported by EnCarve.

They should be treated as development material rather than stable interfaces. Their paths, environment variables, dependencies, and integration points may change as their implementations evolve. They will require further development, integration, and testing before being promoted into the active toolchain-helper directory.

## cl_color: Colored MSVC Diagnostics

MSVC's `cl.exe` does not provide native diagnostic colorization equivalent to GCC or Clang. EnCarve includes **cl_color**, a lightweight wrapper that adds color to MSVC compiler output.

It highlights diagnostic components such as file paths, line and column numbers, severity levels, error codes, quoted names, source-code snippets, and diagnostic caret lines.

The wrapper runs the compiler as a child process and preserves its exit code, allowing it to be used with existing build workflows.

EnCarve's MSVC environment configures it as a CMake compiler launcher:

- `CMAKE_C_COMPILER_LAUNCHER=cl_color.exe`
- `CMAKE_CXX_COMPILER_LAUNCHER=cl_color.exe`

The MSVC build helper also enables `/diagnostics:caret` to provide the source snippets and caret information used by `cl_color`.

**Project:** [harshn05/cl_color](https://github.com/harshn05/cl_color)

## Environment Resolution

Active compiler loaders use `resolve_ToolChains.cmd` to locate the EnCarve-ToolChains module. Other active environment loaders use the EnCarve environment-location mechanism and, where applicable, deployment-generated module paths.

## Notes

The active scripts configure the current terminal environment and PATH; they do not install toolchains. Some helpers require EnCarve runtime variables and the corresponding modules to be available.

Scripts under `for_future/` are excluded from the currently supported toolchain-helper functionality. Their implementation status should be evaluated individually before they are integrated into active workflows.
