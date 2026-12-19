# EnCarve-Python

EnCarve-Python provides a portable WinPython environment for Python-based development within EnCarve.

All Python packages are installed into the bundled WinPython environment. This environment is kept separate from the Python installation provided by MSYS2.

## Current EnCarve build workflow

For a current EnCarve installation, use the **EnCarve-Python Builder** under `Builders/EnCarve-Python/Build/`. The builder selects the matching WinPython distribution and prepares the runtime according to the selected build mode.

- **Minimal:** uses the matching WinPython `dot` distribution and upgrades pip. It does not install the additional configured pip packages.
- **Full (`--full`):** uses the matching WinPython `slim` distribution, upgrades pip, and installs the configured pip packages.

Build commands, configuration, lifecycle behaviour, and validation criteria are documented in the EnCarve-Python Builder chapter.

## Original manual setup (historical)

The following instructions describe the earlier manual setup procedure. They are retained as historical reference material and are **not** the current recommended way to create an EnCarve-Python runtime.

1. Download and extract the recommended WinPython `slim` distribution into this folder.
2. Upgrade pip: `python -m pip install --upgrade pip`
3. Install the packages used by the earlier manual environment: `python -m pip install mayavi art pyvista mkdocs-material pyside6 pyinstaller pytz`

The historical package list is not a declaration that every package is installed by the current Minimal or Full builder. The builder configuration and its build manifest define the current package inventory.
