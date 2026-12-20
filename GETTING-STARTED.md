# EnCarve First-Run Guide

This walkthrough takes a fresh Windows x64 checkout to a working EnCarve development environment with the Base foundation, MSYS2 shell and package manager, and dedicated WinPython runtime. It uses the **Minimal** builds of EnCarve-Base, EnCarve-MSYS2, and EnCarve-Python.

> **Recommended starter path:** Begin with **EnCarve-Base (Minimal) + EnCarve-MSYS2 (Minimal) + EnCarve-Python (Minimal)**. This provides the common Base environment, an initialized MSYS2 environment with `pacman`, and a dedicated Python runtime with `pip`.
>
> EnCarve-ToolChains and EnCarve-DotNet are optional additions. Install them when your development work requires the corresponding compiler toolchains or .NET SDK. All five modules have separate Minimal and Full build configurations.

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

## 2. Prepare Windows prerequisites

Complete these prerequisites before running the EnCarve builders.

### Install the Microsoft Visual C++ Redistributable (x64)

**The Microsoft Visual C++ Redistributable for Visual Studio 2015–2022 (x64) is a Windows prerequisite for the EnCarve development and build environment.** It supplies Microsoft C/C++ runtime DLLs required by native Windows extensions and applications built with MSVC. A clean Windows installation, including Windows Sandbox, may not already have this runtime. Without it, Python packages containing native extensions can fail to import with errors such as `ImportError: DLL load failed`.

Download and install the latest supported x64 redistributable directly from Microsoft:

- [Microsoft Visual C++ Redistributable (x64) - official download](https://aka.ms/vc14/vc_redist.x64.exe)
- [Microsoft documentation: Latest supported Visual C++ Redistributable downloads](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist)

Run the installer and complete the installation. If it offers **Repair** because a compatible runtime is already installed, use that option when troubleshooting a damaged installation. Restart Windows if the installer requests it.

To verify the installation from PowerShell, check the x64 runtime registration:

```powershell
$key = "HKLM:\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64"

if (Test-Path $key) {
    Get-ItemProperty $key |
        Format-List Installed, Version, Major, Minor, Bld
} else {
    Write-Host "Microsoft Visual C++ x64 Redistributable not detected."
}
```

The `Installed` value should be `1`. The runtime DLLs are normally installed in `%SystemRoot%\System32` on 64-bit Windows. Do not download individual runtime DLLs from third-party sites or copy them manually from another computer; use Microsoft's redistributable installer.

### Install 7-Zip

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

## 4. Build EnCarve-MSYS2 (Minimal)

Build the dedicated MSYS2 environment:

```bat
Builders\EnCarve-MSYS2\Build\Build.cmd plan
Builders\EnCarve-MSYS2\Build\Build.cmd build
```

Minimal mode initializes the MSYS2 shell, bootstraps and populates the pacman keyring, performs the required system update passes, and installs the EnCarve profile loader.

It skips the Full-mode configured package installation and additional integrations. This keeps the initial environment smaller while providing the MSYS2 foundation and package manager.

The completed module is staged under a timestamped directory similar to:

```text
Build-Output\
└── Staging\
    └── EnCarve-MSYS2-<build-id>\
        └── EnCarve-MSYS2\
```

The builder uses the shared build-time CPython runtime supplied by EnCarve-Base. This runtime is build infrastructure and is not included as part of the staged MSYS2 module.

## 5. Build EnCarve-Python (Minimal)

Build the dedicated WinPython runtime:

```bat
Builders\EnCarve-Python\Build\Build.cmd plan
Builders\EnCarve-Python\Build\Build.cmd build
```

Minimal mode selects a compatible WinPython `dot` archive and upgrades pip. It does not install the optional package inventory.

The builder uses the shared build-time CPython only to run the builder; the WinPython distribution produced here is a separate runtime module.

The completed module is staged under:

```text
Build-Output\Staging\EnCarve-Python-<build-id>\EnCarve-Python\
```

## 6. Deploy the staged modules

Once all three builds have completed, run from the repository root:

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

You should see non-empty paths for all three variables:

- `ENCARVE_MODULE_BASE_DIR`
- `ENCARVE_MODULE_MSYS2_DIR`
- `ENCARVE_MODULE_PYTHON_DIR`

The runtime modules remain in their respective staging directories. Deployment writes their paths into the module map rather than copying the complete module payloads into the launcher directory.

## 7. Launch EnCarve and verify the environments

Launch the deployed executable:

```bat
EnCarve\EnCarve.exe
```

Choose Windows Terminal, ConEmu, or Alacritty + Zellij from the terminal selection menu. Windows Terminal is selected automatically if you make no selection within three seconds.

### Verify MSYS2

Open the EnCarve MSYS2 environment and run:

```bash
pacman --version
```

This confirms that the MSYS2 package manager is available.

You can inspect installed packages with:

```bash
pacman -Q
```

Use `pacman` to install additional MSYS2 packages as required by your development work.

### Verify Python

Use the **Alt+P** shortcut to activate the Python environment. Then run:

```bat
python --version
python -m pip --version
where python
python -c "import sys; print(sys.executable)"
```

The interpreter path should resolve inside the staged `EnCarve-Python` module, not to the shared build-time CPython under `Builders\EnCarve-Base\Build\runtime\`.

Use `python -m pip install <package>` to install additional Python packages as required.

At this point, you have a locally built and deployed EnCarve starter environment with its Base foundation, MSYS2 package management, and dedicated WinPython runtime.


## Automated build and repeat packaging

For a repository-level build workflow, use [`Build-All.cmd`](COMMAND-REFERENCE.md#build-all-orchestrator). It supports the recommended Base + MSYS2 + Python Starter Pack, optional full builds, and package-only runs that reuse existing staging without rebuilding or deploying.

## Troubleshooting the first run

- **The Base build reports that 7-Zip was not found:** Check `where 7z.exe`. Ensure the directory containing both `7z.exe` and `7z.dll` is on PATH, or place both files in `EnCarve-Base\_Tools\`, then rerun the build.
- **The MSYS2 builder reports a pacman keyring error:** Check the build log for keyring initialization and population failures. The builder requires successful keyring initialization and repository synchronization; do not disable package signature verification.
- **The MSYS2 package manager is unavailable:** Confirm that `ENCARVE_MODULE_MSYS2_DIR` points to the completed MSYS2 staging directory in `EnCarve\EnCarve-Modules.cmd`.
- **The Python builder cannot bootstrap CPython:** Check internet connectivity and confirm that `curl.exe`, `certutil.exe`, and `%SystemRoot%\System32\tar.exe` are available.
- **Deployment says EnCarve-Base staging is missing:** Confirm that the Base build completed successfully and that `Build-Output\Staging\` contains an `EnCarve-Base-<build-id>\EnCarve-Base\` directory.
- **Deployment says the launcher is missing:** Confirm that `EnCarveLauncherBuilder\EnCarve.exe` exists in the checkout. A normal fresh clone includes this tracked executable; rebuilding it is only necessary if it is absent or you changed its source.
- **The Python environment is unavailable:** Inspect `EnCarve\EnCarve-Modules.cmd` and confirm that `ENCARVE_MODULE_PYTHON_DIR` points to the completed Python staging directory. Re-run `Deploy.cmd` after rebuilding or moving a module.

