# EnCarve Verification Summary

> These results were recorded before the project was renamed from WinDev to EnCarve.

EnCarve has been built and locally exercised in both its recommended Minimal starter configuration and a separate Full-mode build run.

## Verification at a glance

| Verification | Result |
|---|---|
| EnCarve-Base + EnCarve-Python (Minimal) | Build, builder validation and combined deployment/smoke test passed |
| All five runtime modules (Full) | 5 builds completed; 5 builder validations passed |
| EvoSim integration | Successfully compiled using EnCarve MSYS2 + Python |
| Reference system | Windows 11, 32 GB RAM |

The Minimal starter path and Full-mode results are separate verification profiles. Passing Full-mode builds does not mean that all five modules are required for the recommended Minimal setup.

## Recommended starter configuration

The recommended first-run configuration is **EnCarve-Base (Minimal) + EnCarve-Python (Minimal)**.

| Module | Mode | Build | Validation |
|---|---|---|---|
| EnCarve-Base | Minimal | Passed | Passed |
| EnCarve-Python | Minimal | Passed | Passed |

The two modules were deployed together and the resulting environment passed the local smoke test. Their approximate combined deployed footprint was **405 MB**: around 330 MB for Base and 75 MB for Python. These are observed deployed-directory sizes, not download or staging sizes.

## Full-mode build results

All five module builders completed successfully, and each builder validation passed.

| Module | Build | Validation |
|---|---:|---:|
| EnCarve-Base | Completed | Passed |
| EnCarve-MSYS2 | Completed | Passed |
| EnCarve-Python | Completed | Passed |
| EnCarve-ToolChains | Completed | Passed |
| EnCarve-DotNet | Completed | Passed |
| **Total** | **5 completed** | **5 passed** |

### Build time and staging footprint

| Module | Approx. build time | Approx. staging size |
|---|---:|---:|
| EnCarve-Base | 15 min | 5.3 GB |
| EnCarve-MSYS2 | 29 min | 7.3 GB |
| EnCarve-Python | 25 min | 4.5 GB |
| EnCarve-ToolChains | 25 min | 6.2 GB |
| EnCarve-DotNet | 9 min | 3.6 GB |
| **Total** | **103 min** | **26.9 GB** |

Build times and staging sizes are approximate observations from this build run, not performance guarantees. The 103-minute figure is the sum of the individual reported durations; it is not necessarily the total elapsed time if builds overlap. Staging size is not deployed footprint, download size, or cache size.

## Real-project integration

The EvoSim computational microstructure simulation code was successfully compiled in the combined **EnCarve MSYS2 + Python** environment. This provides a practical integration check beyond the individual builder validations.

Builder validation confirms that a module passed its defined validation checks. It does not imply that every possible application, project configuration, or workflow has been tested.

## Verification provenance

The published documentation and the two verification runs refer to different repository states:

- **Minimal verification baseline:** [`ea781a792821522781f035e82e788bbf319fda10`](https://github.com/harshn05/WinDev-Builds/commit/ea781a792821522781f035e82e788bbf319fda10)
- **Full-mode build run:** [`e816c89b45c5c5dd135ec3ba5a2e5ab3e71513f4`](https://github.com/harshn05/WinDev-Builds/commit/e816c89b45c5c5dd135ec3ba5a2e5ab3e71513f4)

These commits are in the former repository: `github.com/harshn05/WinDev-Builds`.

The Minimal and Full results are retained as evidence from their respective runs; the documentation commit is not represented as the commit on which either build was performed.

## Scope and limitations

- The Minimal evidence covers the Base + Python starter configuration.
- The Full-mode evidence covers successful builds and builder validation for all five modules.
- The reported Full-mode sizes are staging sizes, not installed deployment sizes.
- The EvoSim result is a local project compilation check in the stated combined environment.
- These results describe the recorded test runs and are not a guarantee for every Windows machine or workload.
