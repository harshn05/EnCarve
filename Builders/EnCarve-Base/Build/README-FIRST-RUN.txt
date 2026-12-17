ENCARVE-BASE BUILDER
FIRST-RUN INSTRUCTIONS
======================

1. EXTRACT THE BUILDER

Keep the complete builder inside the EnCarve repository. Do not extract
Build separately from the repository structure.

2. REQUIREMENTS

- Windows x64.
- Internet connectivity for package downloads.
- Windows curl.exe, tar.exe and certutil.exe for the first CPython bootstrap.
- WinGet for packages configured to use WinGet.
- Windows Installer (msiexec) for MSI-based packages.

No system Python, py.exe, pip, PowerShell, WinPython or MSYS2 Python is needed
to run the builders. All five builders share the CPython runtime managed by
EnCarve-Base. The separate WinPython runtime built by EnCarve-Python is unchanged.

3. FIRST RUN

Open Command Prompt at the EnCarve repository root.

Builders\EnCarve-Base\Build\Build.cmd plan --repo-root "%CD%"
Builders\EnCarve-Base\Build\Build.cmd validate --repo-root "%CD%"
Builders\EnCarve-Base\Build\Build.cmd build --repo-root "%CD%"

Any of the other four builders can also be run first. If the shared runtime is
missing or is not the required version, that builder invokes the Base bootstrap.

4. SHARED CPYTHON BOOTSTRAP

The builder-only runtime is downloaded lazily into:

Build-Output\Downloads\CPython\

The bootstrap downloads the official CPython 3.14.11 Windows AMD64 embeddable
archive from python.org, verifies its published SHA-256, extracts into a
temporary directory, validates the interpreter and standard-library native
extensions, and then activates it. An existing runtime is preserved until the
new runtime passes validation. A failed activation restores the previous one.

The installed runtime lives under:

Builders\EnCarve-Base\Build\runtime\

This directory is ignored by Git and is not part of the EnCarve-Base runtime
module. It is recreated automatically on a clean source checkout when a builder
is first run. The archive remains in the external Build-Output download cache.

5. BUILD OUTPUT

Build-Output contains persistent downloads, logs, staging, and temporary work.
A successful build publishes a timestamped staged module under Build-Output\Staging.

6. BUILD SAFETY

- The existing runtime module is copied into a separate staging directory.
- The original runtime module is not modified during a build.
- Downloaded package assets are cached and verified where metadata is available.
- The staged module is validated before publication.
- Required package failures return a non-zero exit code.

7. UNIT TESTS

The shared CPython contract checks have a Windows CMD entry point:

Builders\EnCarve-Base\Build\tests\test_shared_cpython.cmd

The existing Python unit tests can be run with a separate development Python:

python -m unittest discover -s Builders\EnCarve-Base\Build\tests -v
