#!/usr/bin/env python3
"""Fermi mass-axis correction record (2026-12-29) - deterministic, no sampling.

WHY THIS EXISTS
  Two defects were found in the project's Fermi (T32) channel while ingesting
  Circiello+ 2026 (arXiv:2605.25586, figshare 32304966):

  1. MASS AXIS.  The vendored McDaniel+ 2024 TS profiles (figshare
     24058650.v2) are declared in the source deposit as 40 log-spaced mediator
     masses spanning 1 GeV - 10 TeV (see the deposit's own `*_sed.csv` header:
     `logspace(0, 4, 40)`).  The project's grid was built with
     `logspace(log10(1), log10(1000), 40)` - three decades - so every row above
     index 20 was mislabelled and masses 1-10 TeV were unrepresentable.  The
     standing headline "TS = 13.78 at m_chi = 41.25 GeV" is the SAME row (21)
     on a wrong axis; on the declared axis that row is 142.51 GeV.
     Independent confirmation: summing Circiello+ 2026's per-source profiles
     over that paper's own nested dSph samples reproduces its published peaks
     112.5 / 142.5 / 180.5 GeV ONLY on the four-decade axis
     (v0.3-prelim/code/t32_circiello2026_refit.py).

  2. SIGMA-v MAPPING.  `sigma_v = 1e-3 * (sigma/m)^2` (R11 G10 stopgap) is not
     dimensionally valid: with sigma/m in cm^2/g it produced 1e-7 - 1e-1
     cm^3/s, i.e. 5-19 ORDERS OF MAGNITUDE above the Fermi profile grid
     (1e-28 - 1e-22 cm^3/s).  Every mapped point therefore sat off the grid and
     the code silently clamped to the grid edge, so the Fermi term carried mass
     dependence but no sigma/m information.  It is replaced by a units-declared,
     anchor-calibrated contact-interaction mapping plus an explicit band check,
     and out-of-band points now return exactly 0.0 (no constraint) instead of a
     clamped profile value.

WHAT THIS SCRIPT WRITES
  v0.3-prelim/data/results/t32_fermi_axis_correction.json
  - the corrected axis and the old label it replaces;
  - the McDaniel-derived combined peaks on the corrected axis, per channel and
    per J-prior choice, with the neighbouring grid cells as the discretisation
    interval (these are deterministic grid maxima, not sampled estimates, so no
    seed applies and none is invented);
  - the mapping integrity scan (mapped sigma_v per prior point, band status,
    capped-preference count);
  - what is NOT established (look-elsewhere significance, single-coupling
    bridge validity).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent          # v0.3-prelim/code
ROOT = HERE.parents[1]                          # repo root
sys.path.insert(0, str(HERE))

import t32_fermi_dwarf_channel as t32f          # noqa: E402
import t32_real_likelihood as t32r              # noqa: E402

OUT = ROOT / "v0.3-prelim" / "data" / "results" / "t32_fermi_axis_correction.json"

OLD_AXIS_GEV = np.logspace(np.log10(1.0), np.log10(1000.0), 40)


def peak_report(profile: np.ndarray) -> dict:
    """Deterministic grid maximum + the two neighbouring cells as its interval."""
    flat = int(np.argmax(profile))
    i_m, i_v = divmod(flat, profile.shape[1])
    masses = t32r.MASS_GRID_GEV
    lo = masses[i_m - 1] if i_m > 0 else masses[i_m]
    hi = masses[i_m + 1] if i_m < len(masses) - 1 else masses[i_m]
    return {
        "ts_max": round(float(profile.max()), 4),
        "m_chi_GeV": round(float(masses[i_m]), 4),
        "m_chi_interval_grid_cells_GeV": [round(float(lo), 4), round(float(hi), 4)],
        "mass_grid_resolution_factor": round(float(masses[1] / masses[0]), 4),
        "sigma_v_cm3_s": float(f"{t32r.SIGMA_V_GRID[i_v]:.3e}"),
        "sigma_v_interval_grid_cells_cm3_s": [
            float(f"{t32r.SIGMA_V_GRID[max(i_v - 1, 0)]:.3e}"),
            float(f"{t32r.SIGMA_V_GRID[min(i_v + 1, len(t32r.SIGMA_V_GRID) - 1)]:.3e}")],
        "row_index": i_m,
        "column_index": i_v,
        "row_label_on_the_wrong_3decade_axis_GeV": round(float(OLD_AXIS_GEV[i_m]), 4),
    }


def main() -> int:
    peaks = {}
    for channel in ("bb", "tau"):
        for j_prior in (True, False):
            prof = t32r.get_combined_TS_profile(channel=channel, use_J_prior=j_prior)
            peaks[f"{channel}_Jprior_{j_prior}"] = peak_report(prof)

    # mapping integrity scan over the project's own sigma/m prior
    scan = []
    for lsm in np.arange(-2.0, 1.01, 0.5):
        sm = 10.0 ** lsm
        sv = t32f.sigma_v_from_sidm_cm3_s(sm, 0.0)
        lo, hi = t32f.FERMI_SIGMA_V_BAND_CM3_S
        status = "below_band" if sv < lo else ("above_band" if sv > hi else "inside_band")
        ll = t32f.loglike_fermi_sidm((float(lsm), 0.0), m_chi_GeV=142.51)
        scan.append({"sigma_m_cm2_per_g": float(f"{sm:.3g}"),
                     "mapped_sigma_v_cm3_s": float(f"{sv:.3e}"),
                     "band_status": status,
                     "delta_logL_fermi": round(float(ll), 4)})
    map_status = t32f.get_fermi_map_status()

    bridge = {"one_mediator_equal_to_m_chi": t32f.fermi_bridge_check(0.1, 142.51),
              "light_mediator_10_MeV": t32f.fermi_bridge_check(0.1, 142.51, 0.01)}

    refit_path = ROOT / "v0.3-prelim" / "data" / "results" / "t32_circiello2026_refit.json"
    refit = json.loads(refit_path.read_text(encoding="utf-8")) if refit_path.exists() else None

    payload = {
        "_meta": {
            "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "generator": "v0.3-prelim/code/t32_fermi_axis_correction.py",
            "kind": "deterministic grid re-derivation; no sampler, no seed, no bootstrap",
            "regression_tests": ["v0.3-prelim/tests/test_t32_fermi_axis_and_mapping.py",
                                 "v0.3-prelim/tests/test_t32_real_likelihood.py",
                                 "v0.3-prelim/tests/test_t32_fermi.py"],
        },
        "mass_axis": {
            "corrected_GEV": [float(t32r.MASS_GRID_GEV[0]), float(t32r.MASS_GRID_GEV[-1])],
            "n_points": int(len(t32r.MASS_GRID_GEV)),
            "declared_by_source": "figshare 24058650.v2 deposit: logspace(0, 4, 40); "
                                  "arXiv:2311.04982 Sec. III 'mediator masses between 1 GeV and 10 TeV'",
            "previous_code_axis_GEV": [1.0, 1000.0],
            "label_change_for_row_21_GeV": [round(float(OLD_AXIS_GEV[21]), 4),
                                            round(float(t32r.MASS_GRID_GEV[21]), 4)],
        },
        "sigma_v_axis_cm3_s": [float(t32r.SIGMA_V_GRID[0]), float(t32r.SIGMA_V_GRID[-1])],
        "mcdaniel_derived_peaks_on_corrected_axis": peaks,
        "circiello2026_refit": (refit or {}).get("combined_peaks") if refit else None,
        "sidm_to_sigma_v_mapping": {
            "formula": "sigma_v = FERMI_ALPHA_CM3_PER_S * (sigma/m / 1 cm^2/g)^2 * (100 km/s / v)",
            "alpha_cm3_per_s": t32f.FERMI_ALPHA_CM3_PER_S,
            "alpha_provenance": "calibrated so that the project's standing anchor "
                                "(sigma/m_0 = 0.1 cm^2/g, v = V_REF = 100 km/s) reproduces the "
                                "peak sigma_v 1.366e-26 cm^3/s of the vendored profiles; declared, "
                                "not derived from the UV model",
            "fermi_band_cm3_s": [float(f"{lo:.1e}") for lo in t32f.FERMI_SIGMA_V_BAND_CM3_S],
            "visible_sigma_m_band_cm2_per_g": [
                round(math.sqrt(lo / t32f.FERMI_ALPHA_CM3_PER_S), 4)
                for lo in t32f.FERMI_SIGMA_V_BAND_CM3_S],
            "out_of_band_behaviour": "returns exactly 0.0 (no constraint) with a counter, never a "
                                     "clamped profile edge",
            "signal_preference_default": t32f.FERMI_ALLOW_SIGNAL_PREFERENCE,
            "status_counters_after_scan": map_status,
            "scan": scan,
        },
        "single_coupling_bridge_audit": bridge,
        "not_established": [
            "Global / look-elsewhere significance on THIS (McDaniel 2024, 55-dwarf) grid: "
            "the blank-field null set (BlankFields.tar.gz, 10.28 GB) was downloaded on "
            "2026-12-30 and the correction IS reproduced, but only on the CIRCIELLO 2026 "
            "grid (50 templates, the only deposit that ships blank fields) -- see "
            "t32_fermi_blankfield_independent_pairing.json. The two grids are not the same "
            "analysis (47 shared dwarfs, 0 identical profiles, median max|dTS| 27.2), so "
            "that p-value does not transfer to this grid.",
            "The single-coupling contact bridge is an ORDER-OF-MAGNITUDE audit of how far the "
            "annihilation channel sits from the direct-detection portal, not a prediction; the "
            "coupling it implies is non-perturbative for m_phi above a few GeV.",
            "The Fermi channel constrains the mediator mass through the annihilation channel; it "
            "is NOT a direct sigma/m constraint, and the anchor-calibrated alpha must not be read "
            "as a measurement.",
            "Whether the corrected 142.51 GeV cell changes other canonical conclusions has not been "
            "re-derived here; this file records the axis, the peaks and the mapping only.",
        ],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    tmp.replace(OUT)
    print(json.dumps(payload["mcdaniel_derived_peaks_on_corrected_axis"], indent=2))
    print(json.dumps(payload["sidm_to_sigma_v_mapping"]["scan"], indent=2))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
