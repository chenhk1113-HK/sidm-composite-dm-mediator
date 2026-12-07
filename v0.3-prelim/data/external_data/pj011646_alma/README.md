# PJ011646 ALMA own-pipeline export (vendored)

Vendored input for `scripts/t41_v21_pj011646_alma_slope_refit.py` (registry section 7.32).

**File:** `t41_alma_export_dualdeep.json`
**sha256:** `8f9e88896d7bf430093651492ee9bbdffb33f15bd3b560ae0d6e1b43a25b283d`

## What it contains

Produced by a CASA 6.7.4 (WSL) export step over the band-7 reference image and visibility
measurement set of ALMA project 2022.1.01311.S (PJ011646.8-243702):

- `clumps` - 11 deconvolved clumps: image-plane position, local aspect ratio (flux-weighted
  second moments of the >3 sigma pixels), aperture flux proxy;
- `ring` - the three ring-field summary values used for the two-colour check;
- `vis_u_m`, `vis_v_m`, `vis_freq_ghz`, `vis_vabs` - 13,776 pair-sampled visibility rows
  (u, v in metres, frequency in GHz, median |V| in Jy), sampled with the same recipe as the
  earlier visibility census (861 pairs, step `len//15`, full-res 64/128 channels, field 2) so
  model and observation read identical rows;
- `rms_Jy`, `cell_arcsec`, `n_px`, `center_px`, `core_flux_proxy`, `tag`.

## Provenance and one deliberate edit

The export step ran in WSL against `b7_dual_deep.image` and `b7_wvr.ms`. `b7_wvr.ms` was later
proved to be a **twin copy** of the delivery measurement set (identical scans and NROWS) and was
deleted in the 2026-12-07 workspace cleanup; the retained original is `PJ011646_band7.ms`.

The two host-spelled path strings in the original export header were therefore replaced with the
retained names, and a `provenance_note` field added. **No numeric field was touched** - the clump
catalog and all 13,776 visibility rows are byte-identical to what the recorded run read. VERIFIED by
re-running the refit against the vendored file: the result JSON reproduces leaf-for-leaf, the only two
differences being `wall_s` (4124.1 s -> 4213.3 s, machine load) and the `export` path field itself.
Arm results identical - A_shear0 `gamma_best = 1.29`, identification `1.05-1.53`; B_shear_free
`gamma_best = 1.15`, identification `1.05-1.70`; `theta_E` saturating 3.5 arcsec in arm A reproduced.

## Re-deriving it (not needed for the recorded run)

If a fresh export is ever wanted, the CASA step reads the retained MS and image in WSL:

- image: `/home/lamkuenai/alma/PJ011646/b7_dual_deep.image`
- vis:   `/home/lamkuenai/alma/PJ011646/PJ011646_band7.ms` (or the identical twin name used originally)
- target field: `PJ011646.8` (FIELD_ID 2 in the band-7 MS)

## Do not cite band-3 numbers from here

Band 3 for this field is a genuine non-detection (registry 7.32); this export is band 7 only.
The QA2-derived "SNR 97 / 1.4-1.9 mJy/beam" band-3 figure is retracted and must not be used.
