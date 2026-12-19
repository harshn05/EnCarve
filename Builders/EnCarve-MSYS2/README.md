# EnCarve-MSYS2 Builder

The EnCarve-MSYS2 builder creates a fresh MSYS2 UCRT64 development environment for EnCarve. The package inventory is based on the original `EnCarve-MSYS2` setup instructions, expanded into concrete package names so the builder can verify every requested package.

The current manifest contains **97 explicit package targets**: 13 MSYS utilities and 84 UCRT64 packages.

## Requirements

- Windows
- Internet access to download the MSYS2 installer and packages
- Several gigabytes of free disk space for the complete runtime, temporary extraction, staging copy, and persistent package cache
- A Windows filesystem supporting directory junctions for the temporary cache link (NTFS is recommended)

`Build.cmd` uses the shared builder-host CPython runtime at `Builders\\EnCarve-Base\\Build\\runtime`. If that runtime is missing or invalid, the wrapper automatically calls the EnCarve-Base bootstrap and then runs the builder. A fresh checkout does not require a system Python installation. The shared runtime is build-time infrastructure and is not included in the staged EnCarve-MSYS2 module. The bootstrap requires internet access plus Windows `curl.exe`, `certutil.exe`, and `%SystemRoot%\\System32\\tar.exe`.

## Run

Run commands from the repository root.

```bat
Builders\\EnCarve-MSYS2\\Build\\Build.cmd plan
Builders\\EnCarve-MSYS2\\Build\\Build.cmd plan --full
Builders\\EnCarve-MSYS2\\Build\\Build.cmd build
Builders\\EnCarve-MSYS2\\Build\\Build.cmd build --full
Builders\\EnCarve-MSYS2\\Build\\Build.cmd build --keep-work
```

Minimal mode skips configured package installation, ITK/HDF5 patches, and MINC2 runtime correction. Full mode performs the existing 97-package workflow and all integrations. Both modes initialize the MSYS2 shell, bootstrap and populate the pacman keyring, run two fresh-shell system-update passes, and install the EnCarve profile loader.

## Pacman keyring bootstrap and update contract

A fresh MSYS2 Base SFX extraction does not contain a fully initialized pacman keyring. The builder therefore performs the following steps before repository synchronization:

1. Launch one MSYS2 login shell to initialize the extracted installation.
2. Read the configured `GPGDir` from `pacman.conf` using `pacman-conf.exe`.
3. Export that directory as `GNUPGHOME`, matching the official MSYS2 post-install keyring hook.
4. Run `pacman-key --init` to initialize the keyring and establish its required access permissions.
5. Run `pacman-key --populate msys2` to import the official MSYS2 distribution keyring.
6. Verify that the configured GPG directory exists and is writable.
7. Run `pacman --noconfirm -Syuu` in a fresh login shell. If the first pass exits nonzero because a core update terminates its shell, the builder starts the second pass in a new shell. The second pass must exit successfully.
8. Query the installed pacman package as an additional local-database sanity check.

Keyring initialization or population failures are fatal. Repository synchronization failure on the required second pass is also fatal. The builder never disables package or database signature verification, imports a hardcoded individual maintainer key, or silently continues after failed synchronization.

The official MSYS2 post-install hook follows the same `GNUPGHOME`, `pacman-key --init`, and `pacman-key --populate msys2` sequence. See the upstream [`07-pacman-key.post`](https://github.com/msys2/MSYS2-packages/blob/master/filesystem/07-pacman-key.post) hook and [MSYS2 installer documentation](https://www.msys2.org/docs/installer/).

## Download tuning and persistent package cache

The builder uses a package cache shared across builds:

```text
Build-Output\\Cache\\MSYS2\\pkg
```

The cache directory is derived from the selected `Build-Output` root and the relative `build.package_cache_dir` setting in `Build\\config\\packages.toml`. At build time, a temporary directory junction maps the stable MSYS2 path `/var/cache/encarve-package-cache/pkg` to that external cache. The original `pacman.conf` is restored byte-for-byte and the junction is removed before staging.

The default tuning is `ParallelDownloads = 2` and `DisableDownloadTimeout`. This does not bypass HTTP 429 rate limits or signature verification.

## Tests

Run the module test suite from the repository root:

```bat
Builders\\EnCarve-MSYS2\\Build\\Run-Tests.cmd
```

The CMD entry point invokes PowerShell internally. The test suite covers the package inventory, cache configuration and restoration, keyring bootstrap command construction and failure handling, update retry/fail-fast behaviour, ITK/HDF5 patches, MINC2 runtime DLL handling, profile-loader idempotency, build status, locking, cleanup, and lifecycle contracts.

A full Windows MSYS2 build is still required to verify actual SFX extraction, Windows directory-junction handling, GPG/keyring permissions, repository signature verification, package installation, and runtime integration.
