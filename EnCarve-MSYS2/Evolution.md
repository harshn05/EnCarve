# The Evolution of EnCarve-MSYS2

EnCarve-MSYS2 grew out of the requirements of EvoSim and my PhD work in computational materials science. The project needed a capable C++ environment on Windows, with a GNU toolchain and access to scientific libraries and development utilities.

## Why MSYS2 became part of EnCarve

The work involved more than compiling a small C++ application. The environment needed GCC and GFortran, OpenMP, build tools, scientific computing libraries, visualisation libraries, and supporting utilities. I wanted these tools to work together in a Windows environment while retaining a command-line workflow.

MSYS2 was a practical fit. Its package manager made a large collection of GNU and scientific software available, and its UCRT64 environment provided a consistent native Windows toolchain. It became the main GNU development environment used by EnCarve.

## The original package environment

The initial setup was maintained manually through `pacman`. The package selection grew around the needs of EvoSim and related research workflows. It included compilers and build tools, Qt, VTK, ITK, Armadillo, muParser, OpenCV, Boost, Eigen, PROJ, ADIOS2, SEACAS, HDF5-related components, and a range of supporting command-line and development tools.

The package inventory was refined over time. Some packages were removed when they were unnecessary or disproportionately large. For example, Qt documentation packages were excluded because of their size. The environment was not intended to be a generic installation of every available MSYS2 package; it was a curated development environment.

## Compatibility fixes discovered through use

Maintaining a scientific software stack also exposed integration issues that were not solved simply by installing packages.

One example involved ITK's HDF5 CMake metadata in the MSYS2 package environment. The generated target metadata referred to shared-library names that did not match the library target names available in that setup. EnCarve-MSYS2's build process now applies a narrowly scoped compatibility correction to the relevant ITK CMake files. The patcher checks expected content before changing anything, makes backups, and is designed to be idempotent.

Another runtime detail involved the ITK MINC2 DLL. The original DLL and import library are retained in their existing library locations, while a byte-identical copy is placed in `ucrt64/bin` so that runtime DLL lookup can find it in the expected location.

These fixes are documented separately in `ITK_MSYS2_HDF5_Patches_README.md` and form part of the practical experience accumulated while using the environment.

## Integration with EnCarve-Base

MSYS2 is a separate runtime module, but it is integrated with the rest of EnCarve through Base. The custom MSYS2 profile and the Base environment scripts provide the expected shell and toolchain setup. This keeps the MSYS2 installation independently maintainable without losing the unified EnCarve entry point.

The separation also avoids mixing MSYS2's Python installation with the dedicated WinPython environment maintained by EnCarve-Python.

## From manual installation to a Builder

The original installation relied on a manually maintained package list and repeated `pacman` commands. The EnCarve-MSYS2 Builder now automates the process using a fresh MSYS2 base installation, controlled update passes, an explicit package inventory, persistent package caching, and timestamped staging output.

The package inventory is maintained centrally in the Builder's `Build/config/packages.toml` file. The Builder expands the configured toolchain and Qt package groups into concrete package targets while excluding selected oversized or unnecessary components. Ninja is included explicitly. For the authoritative package list and its current target counts, see the [EnCarve-MSYS2 Builder documentation](../Builders/EnCarve-MSYS2/README.md).

The Builder uses a temporary cache arrangement during the build and restores the original `pacman.conf` byte-for-byte afterwards. It also applies and verifies the ITK/HDF5 and MINC2 runtime adjustments described above.

## What EnCarve-MSYS2 provides today

EnCarve-MSYS2 is the GNU and scientific-computing module in the EnCarve family. It provides the MSYS2 shell utilities and UCRT64 compiler and library environment required for native Windows development, especially C++-based scientific software.

Its evolution has been driven by actual development requirements: first by EvoSim, then by the need to preserve that capable environment in a reproducible, independently buildable, and portable module.
