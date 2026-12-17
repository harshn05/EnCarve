# The Evolution of EnCarve-Python

EnCarve-Python emerged from the Python side of my research and development workflow. During my PhD work on computational materials science and EvoSim, Python was an important companion to C++: it supported scripting, data handling, visualisation, experimentation, and documentation.

## Why a separate Python environment

The goal was to have a portable Python installation that could travel with the EnCarve environment and provide a useful collection of scientific and development packages.

WinPython Slim became the foundation. It offered a Windows-oriented portable distribution and included useful launchers and tools such as IDLE, JupyterLab, Jupyter Notebook, Spyder, and WinPython command prompts. This made it a practical starting point for both interactive work and scripting.

A separate Python module also kept the language environment independent from MSYS2. EnCarve uses MSYS2 for its GNU development stack, but its Python packages are managed through WinPython rather than by mixing the two Python installations.

## Building the package collection

The package collection grew around the work I actually needed to do. It included scientific visualisation and application packages such as Mayavi, PyVista, and PySide6, along with tools for packaging, documentation, and general Python development.

The manually maintained installation included:

- `mayavi`
- `pyvista`
- `pyside6`
- `pyinstaller`
- `mkdocs-material`
- `art`
- `pytz`

The environment was kept intentionally focused rather than treated as a replacement for every possible Python setup. Projects with their own special dependencies can still use their own virtual environments where appropriate.

## Integration with EnCarve-Base

EnCarve-Base provides the environment-loading scripts that make the Python installation available from the common EnCarve terminals. The loader configures the relevant Python paths and development variables so that Python can be used alongside the other EnCarve tools.

The separation from MSYS2 is intentional. It avoids accidental mixing of package managers, interpreters, and binary dependencies between the two environments.

## From manual setup to a Builder

The original workflow involved downloading a suitable WinPython Slim archive, extracting it, upgrading pip, and installing the required packages. The EnCarve-Python Builder now automates that process.

Rather than pinning a Python patch version or WinPython release, the Builder discovers the current Python version from the MSYS2 UCRT64 repository and selects the matching official WinPython release. Minimal mode uses the matching x64 `dot` archive and upgrades pip without installing the additional package collection. Full mode uses the matching x64 `slim` archive, upgrades pip, and installs the packages listed in the Builder configuration. The selected archive is verified against the SHA-256 value published in WinPython's official checksum inventory. If an exact matching distribution or checksum is unavailable, the build fails instead of silently selecting a different version.

This moves the environment from a sequence of personal setup steps to a repeatable module build, while retaining WinPython as the underlying distribution.

## What EnCarve-Python provides today

EnCarve-Python is the dedicated portable Python environment in EnCarve. It supports interactive scientific work, scripting, visualisation, GUI development, packaging, and documentation, while remaining independently maintainable from the MSYS2 runtime.

Its purpose has not changed: provide a ready-to-use Python environment that fits naturally into the broader EnCarve development workflow.
