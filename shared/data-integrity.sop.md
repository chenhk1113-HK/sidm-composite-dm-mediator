---
sop_version: "0.3"
id: data-integrity
kind: sub
title: Data Integrity Check
triggers: [data check, integrity, checksum, schema]
gate: auto
inputs: []
outputs: [integrity_report]
---

# Data Integrity Check

## Purpose
Verify that input data is complete, uncorrupted, and matches expected schema before any experiment runs.

## Steps
1. Confirm `@data` exists and is readable.
2. Compute checksum (sha256 preferred) of critical files / folders under `@data`.
3. Validate basic schema / expected columns / shapes if applicable.
4. Record file sizes, modification times, and checksums.

## Success Criteria
- All required files present under `@data`
- Checksums match previous known-good values (or are newly recorded)
- No obvious corruption or empty files

## Failure Handling
- On mismatch → set status to blocked and surface clear error.
- Do **not** proceed to experiment.

## Field Notes
<!-- Agent may append verified lessons here -->
[verified: 2026-12] Use `sha256sum` for cross-platform consistency; Windows `certutil -hashfile` works but output format differs.
[verified: 2026-12] For HDF5/FITS data, also verify internal dataset structure with `h5ls` / `fitsinfo` beyond file-level checksum.