---
exporter:
  pdf:
    enabled: false
---

# EnCarve v0.1.0-alpha.1

**Release date:** 21 December 2026  
**Release status:** Pre-release  
**Git tag:** `v0.1.0-alpha.1`

EnCarve `v0.1.0-alpha.1` is the first public alpha release of the EnCarve source repository and its documentation.

## Release highlights

- Introduces the EnCarve modular Windows development environment and its five independently maintained modules: EnCarve-Base, EnCarve-MSYS2, EnCarve-Python, EnCarve-ToolChains, and EnCarve-DotNet.
- Provides builders that fetch, validate, stage, and assemble upstream components locally.
- Documents first-run verification for Minimal and Full builds across the five modules.
- Includes example scientific-computing workflows covering EvoSim and MicrostructureStudio.
- Publishes the EnCarve documentation website and consolidated technical reference manual.

## Verification

The first-run verification record documents successful Minimal and Full build validation for all five modules. The recorded validation evidence and its scope are described in the [First-Run Verification](../FIRST-RUN-VERIFICATION.md) chapter.

The verification record distinguishes the original verification baseline from the later builder audit. Refer to that chapter for the exact commits, build IDs, conditions, and limitations.

## Documentation

- [EnCarve Documentation Website](https://harshn05.github.io/EnCarve/)
- [Consolidated Documentation PDF](https://harshn05.github.io/EnCarve/pdf/EnCarve-Documentation.pdf)
- [First-Run Verification](../FIRST-RUN-VERIFICATION.md)
- [Release errata](../errata/EnCarve-Documentation-Erratum_v0.1.0-alpha.1.md)

## GitHub release

[EnCarve v0.1.0-alpha.1 on GitHub](https://github.com/harshn05/EnCarve/releases/tag/v0.1.0-alpha.1)

## Distribution model

EnCarve is built locally from the source repository. This release does not provide prebuilt runtime module bundles, runtime archives, ISO images, or installer binaries as public runtime downloads. The builders retrieve and validate upstream components and assemble the local environment.

## Known documentation correction

A documentation erratum records an extra character in the full audit target revision printed in the released PDF. The abbreviated revision is correct, and the correction does not affect the recorded verification results. See [EnCarve Documentation Erratum: v0.1.0-alpha.1](../errata/EnCarve-Documentation-Erratum_v0.1.0-alpha.1.md) for the exact correction and impact assessment.
