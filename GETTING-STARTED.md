# EnCarve: First-Run Guide

This walkthrough takes a fresh Windows x64 checkout to a working EnCarve terminal with the dedicated WinPython environment. It uses the **Minimal** builds of EnCarve-Base and EnCarve-Python.

> **Recommended starter path:** Begin with EnCarve-Base (Minimal) + EnCarve-Python (Minimal). This is the smallest configuration covered by the first-run verification.
>
> EnCarve-MSYS2, EnCarve-ToolChains, and EnCarve-DotNet are optional additions, not prerequisites for this starter path. All five modules have also completed separate Full-mode builds and builder validation. The Full-mode results and the EvoSim integration check are summarized in the [Verification Summary](tools/docs/FIRST-RUN-VERIFICATION.md).

Run the commands below in **Command Prompt (`cmd.exe`) from the repository root**, unless stated otherwise.

For the complete list of builder, deployment, packaging, testing, and documentation commands, see the **[EnCarve Command Reference](COMMAND-REFERENCE.md)**.

EnCarve is built locally from this source repository. There are no prebuilt runtime bundles or public binary releases to download.

## 1. Get the source

Install Git for Windows if it is not already available, then clone the repository:

```bat
git clone https://github.com/harshn05/EnCarve.git
cd EnCarve
```

Use a writable directory. Build downloads, caches, logs, temporary work, and staged modules are stored under `Build-Output\` by default.

## 2. Prepare 7-Zip

**7-Zip is a prerequisite for the EnCarve-Base Minimal build.** Minimal Base includes selected MSYS2 utility packages distributed as `.pkg.tar.zst` archives, and the builder uses 7-Zip to extract them. The Minimal package selection does not install 7-Zip itself.

Install the official Windows x64 version from [7-Zip](https://www.7-zip.org/). Confirm that `7z.exe` can be found:

```bat
where 7z.exe
```

If 7-Zip is installed in its default directory but is not on PATH, add that directory to the current Command Prompt session and check again:

```bat
set "PATH=%ProgramFiles%\7-Zip;%PATH%"
where 7z.exe
```

If you installed 7-Zip elsewhere, use its actual installation directory. Keep `7z.exe` and its companion `7z.dll` together. Alternatively, place both files in `EnCarve-Base\_Tools\`; the builders also search there.

The first builder invocation also bootstraps the shared build-time CPython runtime. It uses the Windows-provided `curl.exe`, `certutil.exe`, and `%SystemRoot%\System32\tar.exe`. A separate system Python or WinPython installation is not required.

## 3. Build EnCarve-Base (Minimal)

Preview the package plan, then build:

```bat
Builders\EnCarve-Base\Build\Build.cmd plan
Builders\EnCarve-Base\Build\Build.cmd build
```

Wait for the builder to report success. The completed module is published under a timestamped directory similar to:

```text
Build-Output\
└── Staging\
    └── EnCarve-Base-<build-id>\
        └── EnCarve-Base\
            └── Build-Manifest.json
```

The exact build ID is generated at runtime. Do not rename or move the staging directory after deployment, because the generated module map stores its absolute path.

## 4. Build EnCarve-Python (Minimal)

Build the dedicated WinPython runtime:

```bat
Builders\EnCarve-Python\Build\Build.cmd plan
Builders\EnCarve-Python\Build\Build.cmd build
```

Minimal mode selects a compatible WinPython `dot` archive and upgrades pip. It does not install the optional package inventory. The builder uses the shared build-time CPython only to run the builder; the WinPython distribution produced here is a separate runtime module.

The completed module is staged under:

```text
Build-Output\Staging\EnCarve-Python-<build-id>\EnCarve-Python\
```

## 5. Deploy the staged modules

Once both builds have completed, run from the repository root:

```bat
Deploy.cmd
```

The deployment script requires EnCarve-Base and automatically detects the newest valid staging directory for each available module. It validates the selected payloads, copies the repository's native launcher into `EnCarve\`, and creates `EnCarve\EnCarve-Modules.cmd` with the absolute paths to the staged modules.

The native launcher executable is included in the repository at `EnCarveLauncherBuilder\EnCarve.exe`. **You do not need MSVC Build Tools to follow this first-run workflow.** Rebuild the launcher only when you modify its C++ source or embedded launcher scripts; see the [Native Launcher documentation](EnCarveLauncherBuilder/README.md).

The resulting deployment directory is small:

```text
EnCarve\
├── EnCarve.exe
└── EnCarve-Modules.cmd
```

Inspect the generated module map:

```bat
type EnCarve\EnCarve-Modules.cmd
```

You should see non-empty paths for both `ENCARVE_MODULE_BASE_DIR` and `ENCARVE_MODULE_PYTHON_DIR`.

## 6. Launch EnCarve and verify Python

Launch the deployed executable:

```bat
EnCarve\EnCarve.exe
```

Choose Windows Terminal from the terminal selection menu. If you do not make a selection, Windows Terminal is selected automatically after three seconds.

When the EnCarve terminal opens, use the **Alt+P** shortcut to activate the Python environment. Then run:

```bat
python --version
where python
python -c "import sys; print(sys.executable)"
```

The interpreter path should resolve inside the staged `EnCarve-Python` module, not to the shared build-time CPython under `Builders\EnCarve-Base\Build\runtime\`.

At this point, you have a locally built and deployed EnCarve environment with its Base foundation and dedicated WinPython runtime.

## Troubleshooting the first run

- **The Base build reports that 7-Zip was not found:** Check `where 7z.exe`. Ensure the directory containing both `7z.exe` and `7z.dll` is on PATH, or place both files in `EnCarve-Base\_Tools\`, then rerun the build.
- **The Python builder cannot bootstrap CPython:** Check internet connectivity and confirm that `curl.exe`, `certutil.exe`, and `%SystemRoot%\System32\tar.exe` are available.
- **Deployment says EnCarve-Base staging is missing:** Confirm that the Base build completed successfully and that `Build-Output\Staging\` contains a `EnCarve-Base-<build-id>\EnCarve-Base\` directory.
- **Deployment says the launcher is missing:** Confirm that `EnCarveLauncherBuilder\EnCarve.exe` exists in the checkout. A normal fresh clone includes this tracked executable; rebuilding it is only necessary if it is absent or you changed its source.
- **The Python environment is unavailable:** Inspect `EnCarve\EnCarve-Modules.cmd` and confirm that `ENCARVE_MODULE_PYTHON_DIR` points to the completed Python staging directory. Re-run `Deploy.cmd` after rebuilding or moving a module.

## Terminal choices

The native launcher offers these terminal choices:

| Option | Terminal |
|---|---|
| 1 | Windows Terminal |
| 2 | ConEmu |
| 3 | Alacritty + Zellij |
| Q | Exit |

Windows Terminal is selected automatically if no selection is made within three seconds. The development environment shortcuts, including **Alt+P** for Python, are available inside the EnCarve terminal.
