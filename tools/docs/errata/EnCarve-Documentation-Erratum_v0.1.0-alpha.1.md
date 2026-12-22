---
exporter:
  pdf:
    enabled: false
---
# EnCarve Documentation Erratum: v0.1.0-alpha.1

**Release:** `v0.1.0-alpha.1`  
**Affected file:** `EnCarve-Documentation_v0.1.0-alpha.1.pdf`  
**PDF source commit:** `a933366`  
**Date of erratum:** 22 December 2026

---

## Erratum 1: Audit target revision printed with one extra character

**Location:** First-Run Verification chapter, section *Post-Verification Builder Change Audit* (under the heading *Verification Baseline and Post-Verification Change Audit*).

**Line affected:** `Audit target revision (HEAD at the time of audit)`.

The full audit target revision was printed with one extra character in the released documentation PDF.

**Printed in the PDF (41 characters; not a valid Git commit hash):**

```text
29ebb952f281b01a607ae65a3e170d311ac19b71d
```

**Correct value (40 characters):**

```text
29ebb95f281b01a607ae65a3e170d311ac19b71d
```

The abbreviated form `29ebb95` is correct in both cases.

## Impact assessment

**Impact on verification results: None.**

The error is limited to the printed full-length audit target revision. It does not affect the recorded verification results or the underlying build evidence.

The following information in the released PDF remains correct:

- **Verification baseline commit:** `609aca7920c5ea6f66b9b3dbc1961eb60648899a`
- **Yazi correction commit 1:** `6ba14934fb7734e4da383d5121c56ad59300b583`
- **Yazi correction commit 2:** `9dfca545cc994dc53e4e03759d99b9c601260e10`
- The audit findings, Minimal and Full build results, and build IDs are unaffected.
- The incorrect full-length hash appears once in the document.

## Verification

Run the following command in the repository:

```bash
git rev-parse 29ebb95
```

The command should print:

```text
29ebb95f281b01a607ae65a3e170d311ac19b71d
```

## Status

The documentation PDF attached to release `v0.1.0-alpha.1` is intentionally left unmodified so that it remains the exact output generated from source commit `a933366`.

This erratum is the formal correction for the released PDF. The corrected value will be incorporated into subsequent releases of the EnCarve documentation.

## Fixed in the Main Branch

The documentation source has been corrected in the `main` branch.

**Fix commit:** [80fb9d400e7b50fd131fc9bd4600aa8f67577d26](https://github.com/harshn05/EnCarve/commit/80fb9d400e7b50fd131fc9bd4600aa8f67577d26)

---

**EnCarve Project**  
*Release documentation erratum · v0.1.0-alpha.1*
