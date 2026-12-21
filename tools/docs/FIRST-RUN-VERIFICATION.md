# EnCarve First-Run Verification

**Verification date:** 21 December 2026  
**Repository:** https://github.com/harshn05/EnCarve  
**Build source revision:** `609aca7920c5ea6f66b9b3dbc1961eb60648899a`  
**Profiles verified:** All five modules, Minimal and Full  
**Overall result:** PASS

## Verification summary

On 21 December 2026, the author performed fresh Minimal and Full runs of the repository-level `Build-All.cmd` workflow. Both profiles built all five EnCarve modules, completed path-based deployment, and reported successful workflow completion.

The supplied evidence archive contains ten `Build-Status.json` files and ten corresponding `Build-Manifest.json` files. Every status reports `status: completed`, `validation.status: passed`, and `error: null`. Every corresponding manifest reports `build_status: completed`.

| Profile | Command | Reported total duration | Module builds | Workflow result |
|---|---|---:|---:|---|
| Minimal | `Build-All.cmd` | 12 min 17 sec | 5/5 | PASS |
| Full | `Build-All.cmd --full` | 1 hr 16 min 27.322 sec | 5/5 | PASS |

The two profiles were run sequentially on the same Windows x64 machine, with Minimal completed before Full. The author reports that there was no pre-existing EnCarve download cache before these runs and that the internet connection was approximately 40 Mbps (about 5 MB/s).

The phrase *fresh EnCarve build-cache verification* describes the test setup. It does not imply that every cache at every layer was empty: the logs also show metadata, pip and MSVC bootstrap cache activity, while the MSYS2 builder uses its persistent pacman cache directory.

## Verified module builds

### Minimal profile

| Module | Build ID | Build status | Validation |
|---|---|---|---|
| EnCarve-Base | `20261221-133526-204717` | completed | passed |
| EnCarve-MSYS2 | `20261221-133631-936317` | completed | passed |
| EnCarve-Python | `20261221-134010-666149` | completed | passed |
| EnCarve-ToolChains | `20261221-134121-008231` | completed | passed |
| EnCarve-DotNet | `20261221-134614-927483` | completed | passed |

Minimal manifest highlights:

- **EnCarve-MSYS2:** initialized the MSYS2 runtime and recorded 84 installed packages.
- **EnCarve-Python:** WinPython 3.14.10 with pip 26.3.1; no optional Python package inventory was installed in Minimal mode.
- **EnCarve-ToolChains:** MinGW GCC 16.2.0 and MSVC toolset 14.52.37025.
- **EnCarve-DotNet:** .NET SDK 11.0.101 with the portable NuGet directory layout; dependency restore and package seeding were skipped as configured for Minimal mode.

### Full profile

| Module | Build ID | Build status | Validation |
|---|---|---|---|
| EnCarve-Base | `20261221-141122-238770` | completed | passed |
| EnCarve-MSYS2 | `20261221-143149-614881` | completed | passed |
| EnCarve-Python | `20261221-145931-460665` | completed | passed |
| EnCarve-ToolChains | `20261221-151539-730527` | completed | passed |
| EnCarve-DotNet | `20261221-152255-811766` | completed | passed |

Full manifest highlights:

- **EnCarve-Base:** resolved and installed 52 configured packages, including the complete Yazi program-folder payload.
- **EnCarve-MSYS2:** recorded 440 installed packages and applied the configured ITK/HDF5 compatibility integration.
- **EnCarve-Python:** WinPython 3.14.10 with seven configured Python packages, including Mayavi, PyVista, PySide6 and PyInstaller.
- **EnCarve-ToolChains:** MinGW GCC 16.2.0, MSVC toolset 14.52.37025, and the Full-mode LLVM/Clang toolchain.
- **EnCarve-DotNet:** .NET SDK 11.0.101; the Full dependency workflow completed and 50 NuGet package folders were copied into the portable cache.

The Full .NET log records several interrupted NuGet package transfers during restore. The restore subsequently completed, package-update passes succeeded, the portable package cache was populated, validation passed, and the module was published. This is recorded as a recovered transient network issue, not a failed build.

## Module build time and size comparison

The following approximate module-level build times and sizes were recorded for the Minimal and Full profiles during the 21 December 2026 verification.

### Minimal profile

| Module | Approx. build time | Reported size |
|---|---:|---:|
| EnCarve-Base | 1 min | 327 MB |
| EnCarve-MSYS2 | 4 min | 252 MB |
| EnCarve-Python | 1 min | 75 MB |
| EnCarve-ToolChains | 5 min | 2.10 GB |
| EnCarve-DotNet | 1 min | 867 MB |
| **Sum of rounded module build times** | **12 min** | |

### Full profile

| Module | Approx. build time | Reported size |
|---|---:|---:|
| EnCarve-Base | 20 min | 5.3 GB |
| EnCarve-MSYS2 | 27 min | 7.3 GB |
| EnCarve-Python | 15 min | 4.5 GB |
| EnCarve-ToolChains | 7 min | 6.2 GB |
| EnCarve-DotNet | 7 min | 3.6 GB |
| **Sum of rounded module build times** | **76 min** | **26.9 GB** |

These are approximate, author-recorded module measurements. Build times are rounded to whole minutes, so their sums are not expected to equal the more precise Build-All orchestration durations shown in the verification summary. The reported sizes are the individual module sizes recorded for each profile. The Full size sum is an arithmetic sum of those module figures, not a separately measured combined deployment footprint or download size.

## Deployment and application evidence

Both workflow logs report successful path-based deployment of all five staged modules. The generated deployment references the staged payloads directly; it does not copy the complete module payloads into the launcher directory or create directory junctions.

The supplied terminal-and-screenshots evidence documents application-level use:

- **EvoSim (closed source):** tested in the MSYS2 + Python environment.
- **MicrostructureStudio (open source):** tested in the MSVC + .NET environment.

Five screenshots are embedded in each profile's supplied evidence document. The build status and manifests establish builder completion and validation. The application demonstrations are recorded as evidence from the author and are not represented as independent reproduction by the documentation process.

## Yazi inventory audit correction

The Full EnCarve-Base manifest contains one inventory warning: `missing_standalone_files` lists `yazi.exe`. This was a false positive in the README inventory audit, not a missing installed executable.

The package configuration correctly installs Yazi as a program folder at `_Tools/yazi`, and the launcher correctly invokes the nested executable:

```text
Actual executable: EnCarve-Base\_Tools\yazi\yazi.exe
Launcher target:   "%~dp0yazi\yazi.exe" %*
```

The validator expected the executable at the root of `_Tools`. The inventory entry was corrected to `yazi/yazi.exe` in:

`Builders/EnCarve-Base/Build/encarve_build/validator.py`

**Fix commit:** 
The correction was applied in two commits: [`6ba14934fb7734e4da383d5121c56ad59300b583`](https://github.com/harshn05/EnCarve/commit/6ba14934fb7734e4da383d5121c56ad59300b583) (initial path correction, which left an unnecessary quote character in the inventory entry) and [`9dfca545cc994dc53e4e03759d99b9c601260e10`](https://github.com/harshn05/EnCarve/commit/9dfca545cc994dc53e4e03759d99b9c601260e10)(removed the extra quote). The final correction is 9dfca54. Neither commit changes the Yazi package definition, installation destination, launcher, runtime payload, or either completed build.

The correction updates the audit's expected relative path. It does not change the Yazi package definition, installation destination, launcher, runtime payload, or either completed build. It therefore does not invalidate the 21 December verification results. The original Full manifest is retained as evidence of the pre-fix warning. The source correction is recorded separately from the build source baseline.

## Build cache and network conditions

The author reports that no pre-existing EnCarve download cache was present before the verification. The logs show selected package assets and the pinned MSYS2 installer being downloaded during the runs.

The logs also show cache-related activity, including WinPython release/checksum metadata cache updates, pip `Using cached` output, and a cached portable MSVC bootstrap. The MSYS2 builder uses a persistent pacman cache directory. These are recorded explicitly so the test conditions are not overstated.

The author reports an internet connection of approximately **40 Mbps (about 5 MB/s)** during the verification. This is an author-reported network measurement, not a benchmark conducted by the builder.

## Evidence archive

The canonical raw evidence package is the author's 21 December 2026 verification archive. It contains:

- Separate Minimal and Full terminal/log/screenshot DOCX records.
- Five `Build-Status.json` files and five `Build-Manifest.json` files for each profile.
- Module-level third-party notice outputs included in the staged builds.
- The author's laptop and internet-speed notes.

All ten status files and all ten manifests were inspected for this record. The profile-specific terminal/log documents contain the complete orchestration output and the embedded screenshots.
## 9. Verification Baseline and Post-Verification Change Audit

The First-Run Verification evidence is anchored to build source commit:

`609aca7920c5ea6f66b9b3dbc1961eb60648899a`

This commit represents the source baseline against which the Minimal and Full profiles were built and verified on 21 December 2026.

### Post-Verification Builder Change Audit

To assess whether the original verification results remain applicable to the release, the `Builders` directory was audited against the verification baseline using the following Git commands:

```bash
git log --oneline 609aca7..HEAD -- Builders
git diff --stat 609aca7..HEAD -- Builders
git diff --find-renames 609aca7..HEAD -- Builders
```

The commit history, change summary and cumulative source diff were inspected to identify and assess changes introduced under the `Builders` directory after the verification baseline.

The inspection identified a correction to the Yazi executable path in:

`Builders/EnCarve-Base/Build/encarve_build/validator.py`

The correction aligns the standalone-file inventory entry with the existing packaged directory layout, changing the expected relative path from `yazi.exe` to `yazi/yazi.exe`.

This is a validator inventory-path correction only. It does not modify module build logic, package assembly, installer destinations, runtime payloads or generated module contents.

### Verification Impact Assessment

Based on the inspected changes, no modifications affecting the build and packaging behaviour covered by the original First-Run Verification were identified.

Consequently, the post-verification Builder changes do not invalidate the Minimal or Full verification results obtained against source baseline `609aca7920c5ea6f66b9b3dbc1961eb60648899a`.

**Assessment: The original First-Run Verification results remain applicable and valid for the release. Repeating the complete verification solely because of the identified Yazi validator correction is not necessary.**

### Future Maintenance and Re-Verification

Any subsequent changes to builders, runtime modules, build configuration, package definitions or deployment logic should be assessed for their potential impact on the verified behaviour. Relevant verification should be repeated whenever a change affects, or may affect, previously verified functionality.

Documentation-only edits and PDF regeneration do not, by themselves, constitute changes to the runtime verification baseline.

## Verification conclusion

**PASS: Both the five-module Minimal and five-module Full EnCarve profiles completed successfully on 21 December 2026 against build source commit `609aca7920c5ea6f66b9b3dbc1961eb60648899a`.** All ten module status records report completed builds with passed validation, and both Build-All workflows report successful deployment.

The Yazi inventory warning was traced to an incorrect audit path and corrected in the subsequent commit. The original verification results remain valid.
