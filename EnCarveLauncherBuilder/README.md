# EnCarve Native C++ Launcher

This project builds a native Win32 launcher for EnCarve.

## Runtime prerequisite

**The directory containing `EnCarve.exe` must be writable by the user who launches it.** On every launch, the executable extracts the embedded CMD launchers beside itself and overwrites any existing copies. If the executable directory is read-only, launcher startup may fail when those files cannot be written.

The launcher embeds the following resources directly into `EnCarve.exe`:

- `EnCarve.cmd`
- `EnCarve-ConEmu.cmd`
- `EnCarve-Alacritty.cmd`
- `EnCarve.ico`

The three CMD launchers are embedded as RCDATA resources and extracted beside the executable every time it starts, overwriting existing copies.

## Build

Open the EnCarve MSVC x64 Developer Command Prompt where these tools are available in `PATH`:

- `cl.exe` (MSVC C++ compiler)
- `link.exe` (MSVC linker)
- `rc.exe` (Windows Resource Compiler)

Run:

```cmd
build-msvc.cmd
```

The build uses `/MT` to statically link the MSVC runtime. On success, `build-msvc.cmd` creates `EnCarve.exe` inside `EnCarveLauncherBuilder/`. This executable is consumed by `Deploy.PS1`, which copies it into the deployment directory.

## Output

`EnCarve.exe` is the launcher executable produced by this project. It contains the EnCarve application icon and the three CMD scripts.

The executable directory must be writable because the CMD files are extracted beside it on every launch.

## Path-based module deployment

`Deploy.PS1` resolves five runtime module slots from `Build-Output/Staging/` and writes their absolute paths to `EnCarve-Modules.cmd` beside `EnCarve.exe`.

- `EnCarve-Base` is required.
- `EnCarve-MSYS2`, `EnCarve-Python`, `EnCarve-ToolChains`, and `EnCarve-DotNet` are optional.

For each module, deployment selects the newest staging directory whose matching module payload directory exists, then validates the required files for that module. A selected payload that is incomplete causes deployment to fail; it does not fall back to an older build. Missing optional modules are allowed and their paths are written as empty values.

The generated module map defines these variables:

| Variable | Runtime module |
|---|---|
| `ENCARVE_MODULE_BASE_DIR` | `EnCarve-Base` |
| `ENCARVE_MODULE_MSYS2_DIR` | `EnCarve-MSYS2` |
| `ENCARVE_MODULE_PYTHON_DIR` | `EnCarve-Python` |
| `ENCARVE_MODULE_TOOLCHAINS_DIR` | `EnCarve-ToolChains` |
| `ENCARVE_MODULE_DOTNET_DIR` | `EnCarve-DotNet` |

The launcher and EnCarve-Base environment loaders consume these paths directly. The Base module provides the common loaders; the optional modules supply the corresponding MSYS2, WinPython, compiler toolchain, and .NET runtime payloads.

The deployment copies only `EnCarve.exe` and the small module-map file into `EnCarve/`. Runtime modules remain in their staging directories. It does not copy module payloads, create directory junctions, or create symbolic links. This is suitable for locations such as Windows Sandbox mapped folders where junction creation may be denied.

The module map is optional. When it is absent, the launchers retain the original relative-directory and ISO discovery behaviour.

Because the CMD scripts are embedded in `EnCarve.exe`, rebuild `EnCarve.exe` after changing any file under `EnCarveLauncherBuilder`:

```cmd
build-msvc.cmd
```

Then deploy with:

```cmd
Deploy.cmd
```

## Behaviour

- Displays the terminal selection menu once.
- Automatically selects Windows Terminal (option 1) if no input is received within 3 seconds.
- Supports Windows Terminal, ConEmu, and Alacritty + Zellij.
- Launches the selected batch script only once and exits afterward.
- `Q` exits without launching a terminal.
- Supports modules located in separate staging directories through `EnCarve-Modules.cmd`.

## Notes

- This is a Windows x64 console application when built from an x64 MSVC toolchain.
- No Python runtime or PyInstaller bootloader is involved.
- The launcher uses native Win32 APIs and embeds its resources directly into the executable.
