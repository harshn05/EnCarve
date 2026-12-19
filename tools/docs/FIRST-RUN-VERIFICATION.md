# EnCarve Verification Record

This document records the current EnCarve build observations and defines the
recommended starter configuration.

## Recommended starter configuration

The recommended starter environment consists of:

**EnCarve-Base (Minimal) + EnCarve-MSYS2 (Minimal) + EnCarve-Python (Minimal)**

This combination provides the base runtime, MSYS2 package management through
`pacman`, and Python package management through `pip`. Users can install
additional development tools and libraries as required instead of including
the larger ToolChains and .NET modules in the default starter environment.

### Observed Minimal build measurements

| Module | Approx. build time | Approx. reported size |
|---|---:|---:|
| EnCarve-Base | 1 min | 327 MB |
| EnCarve-MSYS2 | 2.5 min | 252 MB |
| EnCarve-Python | 1 min | 75 MB |
| **Recommended starter set** | **4.5 min** | **Approx. 654 MB** |

The time and size totals are arithmetic sums of the individual module
measurements. The size total is not a measurement of the combined deployed
installation footprint.

### Complete Minimal profile

| Module | Approx. build time | Approx. reported size |
|---|---:|---:|
| EnCarve-Base | 1 min | 327 MB |
| EnCarve-MSYS2 | 2.5 min | 252 MB |
| EnCarve-Python | 1 min | 75 MB |
| EnCarve-ToolChains | 2 min | 2.10 GB |
| EnCarve-DotNet | 20 sec | 857 MB |
| **All five modules** | **6 min 50 sec** | **Approx. 3.6 GB** |

## Full build measurements

| Module | Approx. build time | Approx. reported size |
|---|---:|---:|
| EnCarve-Base | 15 min | 5.3 GB |
| EnCarve-MSYS2 | 29 min | 7.3 GB |
| EnCarve-Python | 25 min | 4.5 GB |
| EnCarve-ToolChains | 25 min | 6.2 GB |
| EnCarve-DotNet | 9 min | 3.6 GB |
| **All five modules** | **103 min** | **Approx. 26.9 GB** |

## Measurement conditions and limitations

The operator supplied the Minimal and Full build-summary screenshots on
19 December 2026. Both summaries state that cached downloads were used to
reduce the effect of internet speed.

All times and sizes are approximate operator-reported observations, not
performance guarantees. Totals are arithmetic sums of individual module
figures. They are not asserted to be combined deployed footprints, download
sizes, or cache sizes.

The screenshots do not provide build IDs, manifests, validation results,
machine specifications, or source commit identifiers. Consequently, these
measurements establish observed build time and size only. They do not prove
builder validation or successful integration of the three-module starter
configuration as one deployed environment.

Fresh EnCarve verification should capture each module's build ID, manifest,
`Build-Status.json`, validation result, and source commit. The recommended
three-module starter environment should also receive a combined deployment
and integration test.
