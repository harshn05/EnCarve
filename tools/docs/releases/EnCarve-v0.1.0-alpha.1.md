---
exporter:
  pdf:
    enabled: false
---

---
exporter:
  pdf:
    enabled: false
---

# EnCarve v0.1.0-alpha.1

**First public Alpha release of EnCarve**

**Release date:** 21 December 2026  
**Release status:** Pre-release  
**Git tag:** `v0.1.0-alpha.1`

EnCarve is a modular, source-first Windows development environment designed to bring together portable development tools, compilers, language runtimes, terminals, and development workflows under one integrated structure.

This initial Alpha release makes the EnCarve source repository and documentation publicly available.

## Highlights

- **Modular architecture:** Five independently maintained modules:
  - EnCarve-Base
  - EnCarve-MSYS2
  - EnCarve-Python
  - EnCarve-ToolChains
  - EnCarve-DotNet

- **Automated builders:** Dedicated builders for assembling and validating each module.

- **Minimal and Full profiles:** Choose between a smaller required-component setup and a more comprehensive development environment.

- **Integrated development workflows:** Windows-native toolchains, MSYS2, Python, .NET, terminal configurations, and supporting development utilities.

- **Portable environment integration:** Environment loaders and configuration scripts connect independently built modules into a unified development workflow.

## First-Run Verification

On 21 December 2026, both Minimal and Full build profiles were successfully verified on Windows x64.

- All five modules completed in each profile.
- All ten module validation records passed.
- Both Build-All workflows completed successfully.
- Path-based deployment was verified.
- Application-level demonstrations included EvoSim and MicrostructureStudio.

See the [First-Run Verification record](https://harshn05.github.io/EnCarve/tools/docs/FIRST-RUN-VERIFICATION/) for the detailed results and evidence.

## Distribution

This is a **source-and-documentation release**.

- Source code and builder scripts are available in this repository.
- Documentation is available on the EnCarve website.
- No prebuilt runtime modules, runtime archives, or ISO images are distributed with this release.
- Users build the required modules locally using the provided builders.

Project-owned helper executables included in the repository are not prebuilt EnCarve runtime distributions.

Third-party components obtained by the builders remain subject to their respective upstream licenses and terms.

## Documentation

- [EnCarve Documentation](https://harshn05.github.io/EnCarve/)
- [Technical Overview](https://harshn05.github.io/EnCarve/tools/docs/EnCarve-Technical-Overview/)
- [First-Run Verification](https://harshn05.github.io/EnCarve/tools/docs/FIRST-RUN-VERIFICATION/)
- [Consolidated Documentation PDF](https://github.com/harshn05/EnCarve/releases/download/v0.1.0-alpha.1/EnCarve-Documentation_v0.1.0-alpha.1.pdf)
- [GitHub Repository](https://github.com/harshn05/EnCarve)

## Documentation Erratum

Following publication, a documentation error was identified in the released reference PDF.

The full audit target revision in the First-Run Verification chapter contains one extra character. The abbreviated revision is correct, and the error does not affect the recorded verification results or underlying build evidence.

The original release PDF is intentionally preserved. A separate erratum document provides the exact correction, impact assessment, and verification instructions.

- [Read the Documentation Erratum](https://harshn05.github.io/EnCarve/tools/docs/errata/EnCarve-Documentation-Erratum_v0.1.0-alpha.1/)
- [Download the Erratum PDF](https://github.com/harshn05/EnCarve/releases/download/v0.1.0-alpha.1/EnCarve-Documentation-Erratum_v0.1.0-alpha.1.pdf)

## Alpha Status

EnCarve is at an early stage of development. This release establishes the initial public source baseline and documents the verified build workflows.

Expect ongoing development, refinements, compatibility improvements, and changes to module configuration and tooling.

Feedback, bug reports, and contributions are welcome.

---

**License:** MIT

**Version:** `v0.1.0-alpha.1`
