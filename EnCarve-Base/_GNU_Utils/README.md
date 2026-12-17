# Command-Line Utilities

This directory contains selected command-line utilities from BusyBox and the MSYS2 project.

## Directory Structure

| Directory | Contents |
|---|---|
| `_BUSYBOX_64U` | Standalone BusyBox executable and its command-line utilities |
| `_MSYS2` | Selected executables and supporting DLLs collected from official MSYS2 binary packages |

## Maintenance

- **BusyBox:** The standalone `busybox64u.exe` binary is downloaded from [Frippery](https://frippery.org/busybox/). Its utilities are made available through EnCarve environment initialization scripts.
- **MSYS2 utilities:** Selected files from official MSYS2 binary packages are collected by the EnCarve-Base Builder. A complete MSYS2 installation is not required for the current automated build process.

The `_MSYS2` subdirectory also retains documentation of the original manual collection workflow, which predates the builder.

See [EnCarve-Base Builder](../../Builders/EnCarve-Base/Build/README.md) for the current automated maintenance process.
