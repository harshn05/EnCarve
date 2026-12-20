# EnCarve First-Run Verification

**Verification date:** 20 December 2026  
**Repository:** https://github.com/harshn05/EnCarve  
**Evidence source revision:** `8defbeffbe61c918a72dc7dee0429aadd4825d99`  
**Profile verified:** All five modules, Minimal mode  
**Overall result:** PASS

## Verification outcome

The complete EnCarve Minimal profile was built, deployed, launched, and exercised successfully.

All five module builders reported `completed`, and each corresponding `Build-Status.json` recorded `validation.status: passed` with `error: null`. The operator then confirmed that all five modules worked together in the deployed EnCarve environment and that their own sample programs compiled and ran successfully.

This is an end-to-end operator verification, not merely a record of independent builder completion.

## Verified module set

| Module | Mode | Build ID | Builder validation | Runtime / integration result |
|---|---|---|---|---|
| EnCarve-Base | Minimal | `20261220-103545-638925` | PASS | Integrated launcher base; operator confirmed environment working |
| EnCarve-MSYS2 | Minimal | `20261220-103552-100234` | PASS | MSYS2 environment launched and worked |
| EnCarve-Python | Minimal | `20261220-103756-040365` | PASS | Python 3.14.10 launched from EnCarve runtime |
| EnCarve-ToolChains | Minimal | `20261220-103809-638456` | PASS | GCC 16.2.0 and MSVC 14.52 discovered and exercised |
| EnCarve-DotNet | Minimal | `20261220-104008-336968` | PASS | .NET SDK 11.0.101 launched from EnCarve runtime |

## First-run runtime checks

The operator supplied terminal screenshots showing these executable resolutions and version outputs:

| Environment | Executable selected from EnCarve | Reported version |
|---|---|---|
| Python | `EnCarve-Python\python\python.exe` | Python 3.14.10 |
| MinGW | `EnCarve-ToolChains\mingw64\bin\gcc.exe` | GCC 16.2.0 |
| MSVC | `EnCarve-ToolChains\msvc\...\Hostx64\x64\cl.exe` | MSVC toolset 14.52.37025 |
| .NET | `EnCarve-DotNet\dotnet.exe` | .NET SDK 11.0.101 |

The screenshots showed EnCarve's staged executable paths ahead of system-installed Python and .NET executables in `where` output.

The operator additionally confirmed:

- The EnCarve launcher starts successfully.
- All five modules are detected and work together.
- The configured environment entries are available.
- The operator's own sample programs were compiled and run successfully.

MSYS2 was also opened and exercised as part of the integrated environment verification. Its exact shell/package-manager version output was not separately captured in the supplied screenshots.

## Minimal build measurements

The following approximate build-time and size figures are carried forward from the earlier project record.

| Module | Approx. build time | Approx. reported size |
|---|---:|---:|
| EnCarve-Base | 1 min | 327 MB |
| EnCarve-MSYS2 | 2.5 min | 252 MB |
| EnCarve-Python | 1 min | 75 MB |
| EnCarve-ToolChains | 2 min | 2.10 GB |
| EnCarve-DotNet | 20 sec | 857 MB |
| **All five modules** | **6 min 50 sec** | **Approx. 3.6 GB** |

The total duration and size are arithmetic sums of the displayed per-module figures. The size total is not a measurement of the combined deployed installation footprint.

### Recommended starter configuration

The recommended starter configuration remains unchanged:

**EnCarve-Base (Minimal) + EnCarve-MSYS2 (Minimal) + EnCarve-Python (Minimal)**

| Module set | Approx. build time | Approx. reported size |
|---|---:|---:|
| Recommended three-module starter set | 4.5 min | Approx. 654 MB |

These are arithmetic sums of the same per-module measurements, not a separately measured combined installation.

## Full build reference measurements

The Full-mode figures below are reference estimates. Full mode was not part of this verification.

| Module | Approx. build time | Approx. reported size |
|---|---:|---:|
| EnCarve-Base | 15 min | 5.3 GB |
| EnCarve-MSYS2 | 29 min | 7.3 GB |
| EnCarve-Python | 25 min | 4.5 GB |
| EnCarve-ToolChains | 25 min | 6.2 GB |
| EnCarve-DotNet | 9 min | 3.6 GB |
| **All five modules** | **103 min** | **Approx. 26.9 GB** |

They are not claimed as freshly rerun or verified on 20 December 2026.

## Build and cache observations

The supplied manifests record cached downloads for the MSYS2 installer, WinPython archive, and MinGW archive. The WinPython release metadata and checksum inventory were also reported as served from the local metadata cache during the successful Python build.

This run therefore demonstrates successful operation with the available local caches. It is not evidence of a fully offline build.

## Evidence and scope

The verification covers the five module builds and their integrated deployment. The `Build-All.cmd` orchestration workflow was not exercised as part of this verification.

The verification is based on:

- Five uploaded `Build-Status.json` records.
- Five corresponding uploaded `Build-Manifest.json` records.
- Launcher and environment terminal screenshots supplied by the operator.
- Operator confirmation that all five modules work together and that their sample programs compile and run.

The uploaded status records show successful completion and passed builder validation. The manifests identify the module build IDs and selected runtime/toolchain versions. Runtime screenshots independently show Python, GCC, MSVC, and .NET executable resolution and version output.

The operator's sample-code compilation and execution confirmation is recorded as operator attestation. The individual source files, compiler command transcripts, and program output logs were not included in the evidence package.

Build times and sizes remain approximate reported measurements carried forward from the earlier project record. The uploaded manifests do not provide per-module size measurements.

## Verification baseline and maintenance

This verification record is anchored to the EnCarve source revision `8defbeffbe61c918a72dc7dee0429aadd4825d99`, which identifies the builder and runtime source state covered by the supplied build and integration evidence. The PDF generation revision is intentionally not recorded here: rebuilding the documentation or regenerating the PDF does not create a new runtime verification result and should not change this evidence reference.

If a later repository change modifies a builder, runtime module, build configuration, or deployment logic covered by this record, assess the impact and repeat the relevant verification before continuing to rely on this result. Documentation-only changes and PDF regeneration do not, by themselves, invalidate the recorded runtime evidence.

## Verification conclusion

**PASS: EnCarve's complete five-module Minimal profile was built, deployed, launched, and verified as an integrated working environment.**

The first-run verification milestone is complete for the Minimal profile. Full-mode verification remains a separate future activity.
