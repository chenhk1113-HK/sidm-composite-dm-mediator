"""
t32_fermi_channel_exposure_audit.py — who consumed the broken Fermi channel,
and how far the corrected axis + corrected mapping move them.

Context (2026-12-29): two defects were fixed in the Fermi dSph channel.
  1. MASS_GRID_GEV spanned three decades (1 GeV - 1 TeV) while the figshare
     24058650.v2 deposit and arXiv:2311.04982 declare four (1 GeV - 10 TeV).
  2. sigma_v = 1e-3 * (sigma/m)^2 was unit-invalid and landed 5-19 decades
     above the profile grid ceiling, so every evaluation was clamped.

This script answers the question a commit decision needs: WHICH code and WHICH
standing numbers actually touched those two defects, and by how much the channel
moves when they are corrected. It is deterministic (a fixed prior box, no
sampler), and it reproduces the old behaviour by (a) swapping the module mass
grid back to three decades and (b) scaling the mapped <sigma v> by
1e-3 / FERMI_ALPHA_CM3_PER_S, which is exactly the old constant.

Run:
  PYTHONUTF8=1 .venv-sidm-bench/Scripts/python.exe \
      v0.3-prelim/code/t32_fermi_channel_exposure_audit.py
Output: v0.3-prelim/data/results/t32_fermi_channel_exposure_audit.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))

import config  # noqa: E402
import sidm_velocity_dependent as svd  # noqa: E402
import t32_fermi_dwarf_channel as t32f  # noqa: E402
import t32_real_likelihood as t32r  # noqa: E402

OLD_MASS_GRID_GEV = np.logspace(np.log10(1.0), np.log10(1000.0), 40)   # defective
NEW_MASS_GRID_GEV = np.logspace(np.log10(1.0), np.log10(10000.0), 40)  # declared axis
OLD_MAP_CONSTANT = 1.0e-3
MCHI_SCAN_GEV = (10.0, 50.0, 142.51, 500.0)
ENTRY_POINTS = ("loglike_fermi_real", "loglike_fermi_sidm", "loglike_fermi_dwarf",
                "loglike_5channel_with_fermi", "loglike_5channel_without_fermi")


def scan_consumers() -> dict:
    """Find every tracked module that calls a Fermi entry point, read from disk."""
    dirs = [REPO / "v0.3-prelim" / "code", REPO / "v0.3-prelim" / "tests", REPO / "scripts"]
    hits: dict = {}
    for d in dirs:
        if not d.exists():
            continue
        for path in sorted(d.rglob("*")):
            if path.suffix not in {".py", ".md", ".json"} or not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            used = [name for name in ENTRY_POINTS if name in text]
            if not used:
                continue
            hits[str(path.relative_to(REPO)).replace("\\", "/")] = {
                "entry_points": used,
                "kind": ("producer" if path.name in {"t32_real_likelihood.py",
                                                     "t32_fermi_dwarf_channel.py"}
                         else "test" if "test" in path.name else "consumer"),
                "size_bytes": path.stat().st_size,
            }
    return hits


def scan_canonical_touch() -> dict:
    """Does any canonical/paper-facing artifact carry a Fermi channel number?"""
    targets = {
        "canonical_numbers.json": REPO / "v0.3-prelim" / "data" / "results" / "canonical_numbers.json",
        "scripts/constants.py": REPO / "scripts" / "constants.py",
    }
    out: dict = {}
    for label, path in targets.items():
        if not path.exists():
            out[label] = {"exists": False}
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lines = [i + 1 for i, ln in enumerate(text.splitlines()) if "fermi" in ln.lower()]
        out[label] = {"exists": True, "fermi_line_count": len(lines), "fermi_lines": lines[:20]}
    # Which modules define the 8 published channels used by the paper table?
    published = sorted(p.name for p in (REPO / "v0.3-prelim" / "code").glob("*205*"))
    out["published_channel_modules"] = published
    for name in published:
        text = (REPO / "v0.3-prelim" / "code" / name).read_text(encoding="utf-8", errors="replace")
        out[f"published_channel_module::{name}::fermi_hits"] = text.lower().count("fermi")
    return out


def ab_over_prior_box() -> dict:
    """Old behaviour vs new behaviour over the project's own SIDM prior box."""
    lo_s, hi_s = config.LOG_SIGMA_M_RANGE
    lo_a, hi_a = config.A_RANGE
    ls_grid = np.linspace(lo_s, hi_s, 13)
    a_grid = np.linspace(lo_a, hi_a, 5)
    scale = OLD_MAP_CONSTANT / t32f.FERMI_ALPHA_CM3_PER_S
    band_lo, band_hi = t32f.FERMI_SIGMA_V_BAND_CM3_S

    live_grid = t32r.MASS_GRID_GEV.copy()
    rows: list = []
    try:
        for ls in ls_grid:
            for a in a_grid:
                sigma_m_0 = 10.0 ** ls
                sm_v = svd.sigma_m_effective(sigma_m_0, a, t32f.FERMI_MAP_V_KMS)
                sv_new = t32f.FERMI_ALPHA_CM3_PER_S * sm_v ** 2
                sv_old = OLD_MAP_CONSTANT * sm_v ** 2

                t32r.MASS_GRID_GEV = OLD_MASS_GRID_GEV
                ll_old = float(t32r.loglike_fermi_real(50.0, sv_old, "bb", True))
                t32r.MASS_GRID_GEV = NEW_MASS_GRID_GEV
                ll_old_gridfixed = float(t32r.loglike_fermi_real(50.0, sv_old, "bb", True))
                ll_new_nocap = float(t32r.loglike_fermi_real(50.0, sv_new, "bb", True))
                ll_new = float(t32f.loglike_fermi_sidm((ls, a), m_chi_GeV=50.0))

                rows.append({"log10_sigma_m_0": float(ls), "a": float(a),
                             "sigma_m_at_100kms": float(sm_v),
                             "sigma_v_old_cm3_s": float(sv_old),
                             "sigma_v_new_cm3_s": float(sv_new),
                             "old_clamped_above_ceiling": bool(sv_old > band_hi),
                             "new_band": ("below" if sv_new < band_lo else
                                          "above" if sv_new > band_hi else "inside"),
                             "ll_old": ll_old,
                             "ll_old_axis_fixed": ll_old_gridfixed,
                             "ll_new_no_cap": ll_new_nocap,
                             "ll_new_live": ll_new})
    finally:
        t32r.MASS_GRID_GEV = live_grid

    old_vals = np.array([r["ll_old"] for r in rows])
    new_vals = np.array([r["ll_new_live"] for r in rows])
    n_clamped = sum(r["old_clamped_above_ceiling"] for r in rows)
    n_new_zero = sum(1 for r in rows if r["ll_new_live"] == 0.0)

    # Does the old channel carry any sigma/m information?  Spread across the
    # sigma/m axis at fixed a (a clamped channel gives zero spread).
    slope_old, slope_new = [], []
    for a in a_grid:
        sel = [r for r in rows if r["a"] == a]
        x = np.array([r["log10_sigma_m_0"] for r in sel])
        slope_old.append(float(np.polyfit(x, [r["ll_old"] for r in sel], 1)[0]))
        slope_new.append(float(np.polyfit(x, [r["log10_sigma_m_0"] for r in sel], 1)[0]))

    return {
        "grid": {"log10_sigma_m_0": [float(lo_s), float(hi_s)],
                      "a": [float(lo_a), float(hi_a)],
                      "v_kms": t32f.FERMI_MAP_V_KMS, "m_chi_GeV": 50.0,
                      "n_points": len(rows)},
        "sigma_v_old_range_cm3_s": [float(min(r["sigma_v_old_cm3_s"] for r in rows)),
                                    float(max(r["sigma_v_old_cm3_s"] for r in rows))],
        "sigma_v_new_range_cm3_s": [float(min(r["sigma_v_new_cm3_s"] for r in rows)),
                                    float(max(r["sigma_v_new_cm3_s"] for r in rows))],
        "analysed_band_cm3_s": [float(band_lo), float(band_hi)],
        "old_points_clamped_above_ceiling": n_clamped,
        "new_band_counts": {k: sum(1 for r in rows if r["new_band"] == k)
                            for k in ("below", "inside", "above")},
        "ll_old_min_max": [float(old_vals.min()), float(old_vals.max())],
        "ll_old_spread_dex_free": float(old_vals.max() - old_vals.min()),
        "ll_new_live_min_max": [float(new_vals.min()), float(new_vals.max())],
        "ll_new_live_points_with_no_constraint": n_new_zero,
        "d_ll_new_minus_old_max_abs": float(np.abs(new_vals - old_vals).max()),
        "slope_dll_dlog10_sigma_m_old": [round(s, 6) for s in slope_old],
        "slope_dll_dlog10_sigma_m_new": [round(s, 6) for s in slope_new],
        "axis_only_effect_ll_old_vs_axis_fixed": {
            "max_abs_delta": float(max(abs(r["ll_old"] - r["ll_old_axis_fixed"]) for r in rows)),
            "note": "same broken mapping, only the mass axis corrected"},
        "rows": rows,
    }


def mass_anchor_scan() -> dict:
    """Where the corrected axis puts the anchor on the combined bb profile."""
    out: dict = {}
    grid_new = t32r.get_mass_grid_GeV()
    combined = t32r.get_combined_TS_profile("bb", True)
    i, j = np.unravel_index(int(np.argmax(combined)), combined.shape)
    out["new_axis_peak"] = {"mass_GeV": float(grid_new[i]), "sigma_v_cm3_s":
                            float(t32r.SIGMA_V_GRID[j]), "TS": float(combined[i, j])}
    grid_old = OLD_MASS_GRID_GEV
    out["old_axis_label_of_same_row"] = {"row_index": int(i),
                                         "mass_GeV_old_label": float(grid_old[i]),
                                         "mass_GeV_new_label": float(grid_new[i])}
    out["loglike_at_anchor_new_axis"] = float(
        t32r.loglike_fermi_real(142.51, t32r.SIGMA_V_GRID[j], "bb", True))
    out["row_like_values_at_mchi_scan"] = {
        f"{m:g} GeV": float(t32r.loglike_fermi_real(m, 1.366e-26, "bb", True))
        for m in MCHI_SCAN_GEV}
    return out


def main() -> int:
    payload = {
        "_meta": {
            "generated_by": "v0.3-prelim/code/t32_fermi_channel_exposure_audit.py",
            "seed_note": "deterministic audit: a fixed 65-point grid over config.LOG_SIGMA_M_RANGE x "
                         "config.A_RANGE plus grid-row arithmetic; no sampler, no RNG, no fitted "
                         "quantity, therefore no seed and no credible interval apply. Every number is "
                         "reproducible by re-running the script.",
            "purpose": "scope and magnitude of the 2026-12-29 Fermi axis + mapping fixes",
            "defective_constants": {"old_mass_grid_GeV": [1.0, 1000.0, 40],
                                    "correct_mass_grid_GeV": [1.0, 10000.0, 40],
                                    "old_map_constant_cm3_s_per_cm2_g_sq": OLD_MAP_CONSTANT,
                                    "new_map_constant_cm3_s_per_cm2_g_sq":
                                        float(t32f.FERMI_ALPHA_CM3_PER_S)},
            "FERMI_ALLOW_SIGNAL_PREFERENCE": bool(t32f.FERMI_ALLOW_SIGNAL_PREFERENCE),
        },
        "consumers": scan_consumers(),
        "canonical_and_paper_facing_touch": scan_canonical_touch(),
        "anchor_scan": mass_anchor_scan(),
        "parameter_grid_ab": ab_over_prior_box(),
    }
    out_path = REPO / "v0.3-prelim" / "data" / "results" / "t32_fermi_channel_exposure_audit.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    ab = payload["parameter_grid_ab"]
    print("consumers by kind:")
    counts: dict = {}
    for name, rec in payload["consumers"].items():
        counts[rec["kind"]] = counts.get(rec["kind"], 0) + 1
    print("  ", counts)
    for name, rec in sorted(payload["consumers"].items()):
        if rec["kind"] == "consumer":
            print("   consumer:", name, rec["entry_points"])
    print("canonical/paper touch:", json.dumps(
        {k: v for k, v in payload["canonical_and_paper_facing_touch"].items()},
        ensure_ascii=False)[:900])
    print("anchor:", json.dumps(payload["anchor_scan"], ensure_ascii=False))
    print("prior box A/B:")
    for key in ("sigma_v_old_range_cm3_s", "sigma_v_new_range_cm3_s",
                "old_points_clamped_above_ceiling", "new_band_counts",
                "ll_old_min_max", "ll_new_live_min_max",
                "ll_new_live_points_with_no_constraint", "d_ll_new_minus_old_max_abs",
                "slope_dll_dlog10_sigma_m_old", "slope_dll_dlog10_sigma_m_new",
                "axis_only_effect_ll_old_vs_axis_fixed"):
        print("  ", key, "=", json.dumps(ab[key], ensure_ascii=False))
    print("written:", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
