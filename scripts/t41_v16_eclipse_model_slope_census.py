#!/usr/bin/env python
"""t41_v16 — free-slope DIAGNOSTIC on released ECLIPSE DR1 model maps (record-only pilot).

PAIRING: CANONICAL PAIR (v19.2-E live). This script imports NO amplitude constants and does not
touch sigma_eff; it measures geometry (mass-profile logarithmic slopes) of the released models.

What this is: for every system in catalogue_part_01.zip (753 systems), read the released PyAutoLens
convergence (kappa) and deflection maps, compute the annulus-averaged convergence profile kappa(r)
about the model centre, and derive the enclosed-mass logarithmic slope
    gamma_M(r) = d ln M(<r) / d ln r = 2 + d ln kappa_ann(r) / d ln r
(which is unit-free: any uniform grid scale cancels in logarithmic derivatives). Reference points:
SIE gives gamma_M = 1 exactly; a cored/isothermal-with-core model gives < 1 in the interior.

HONEST LIMITS (declared, recorded in the JSON):
- These maps come from the released automated models, whose mass model is SIE + external shear:
  the slope near -1 for kappa is MODEL-IMPOSED. This census therefore measures what the DR1
  catalogue models assume/fit, NOT a free slope fitted to the data. It is the baseline a real
  free-slope remodelling must beat; the data refit itself needs Euclid HQ VIS pixels, which are
  NOT in the Zenodo record (model products only).
- Maps are 102x102 grid units; grid pixel scale is treated as arbitrary (cancels in log slopes).
- Annular averaging about the grid centre ignores ellipticity/shear asymmetry (declared).

Record-only: zero new model parameters; not wired into the likelihood ladder.
"""
from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import numpy as np
from astropy.io import fits

REPO = Path(__file__).resolve().parents[1]
ZIP_PATH = REPO / "data" / "reference" / "eclipse" / "catalogue_part_01.zip"
OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v16_eclipse_model_slope_census.json"

RADIAL_BANDS = {"inner": (3, 12), "at_crit": (12, 30), "outer": (30, 48)}  # grid pixels (declared)


def annular_profiles(kappa: np.ndarray, alphax: np.ndarray, alphay: np.ndarray):
    ny, nx = kappa.shape
    cy, cx = (ny - 1) / 2.0, (nx - 1) / 2.0
    yy, xx = np.mgrid[0:ny, 0:nx]
    r = np.hypot(yy - cy, xx - cx)
    a = np.hypot(alphax, alphay)
    rb = np.arange(0.5, min(cx, cy), 1.0)
    kappa_ann = np.array([kappa[(r >= lo) & (r < lo + 1)].mean() for lo in rb])
    alpha_ann = np.array([a[(r >= lo) & (r < lo + 1)].mean() for lo in rb])
    return rb + 0.5, kappa_ann, alpha_ann


def gamma_m_in_band(r: np.ndarray, kappa_ann: np.ndarray, lo: float, hi: float):
    """gamma_M = 2 + d ln kappa / d ln r via least squares in log-log over the band."""
    m = (r >= lo) & (r < hi) & (kappa_ann > 1e-6) & (r > 0.5)
    if m.sum() < 3:
        return None
    lr, lk = np.log(r[m]), np.log(kappa_ann[m])
    slope = np.polyfit(lr, lk, 1)[0]
    return 2.0 + slope


def crit_radius(r: np.ndarray, kappa_ann: np.ndarray):
    """radius where the annulus-mean kappa crosses 1 (proxy for theta_E; declared proxy)."""
    below = np.where(kappa_ann < 1.0)[0]
    if len(below) == 0 or below[0] == 0:
        return None
    i = below[0]
    r0, r1, k0, k1 = r[i - 1], r[i], kappa_ann[i - 1], kappa_ann[i]
    if k0 == k1:
        return float(r0)
    return float(r0 + (1.0 - k0) * (r1 - r0) / (k1 - k0))


def main():
    z = zipfile.ZipFile(ZIP_PATH)
    systems = sorted({n.split("/")[1] for n in z.namelist()
                      if n.count("/") >= 2 and n.endswith("convergence.fits")})
    per_system = {}
    for sysid in systems:
        base = f"dr1_catalogue_v5_full/{sysid}/"
        try:
            hc = fits.open(io.BytesIO(z.read(base + "convergence.fits")))
            hd = fits.open(io.BytesIO(z.read(base + "deflections.fits")))
            kappa = hc["CONVERGENCE"].data
            ax = hd["DEFLECTIONS_X"].data
            ay = hd["DEFLECTIONS_Y"].data
        except Exception as exc:  # declared: record the failure, do not skip silently
            per_system[sysid] = {"error": str(exc)[:120]}
            continue
        r, kappa_ann, alpha_ann = annular_profiles(kappa, ax, ay)
        gammas = {b: gamma_m_in_band(r, kappa_ann, *band) for b, band in RADIAL_BANDS.items()}
        rc = crit_radius(r, kappa_ann)
        gam_at_crit = None
        if rc is not None:
            lo, hi = max(rc - 4.0, 1.0), rc + 4.0
            gam_at_crit = gamma_m_in_band(r, kappa_ann, lo, hi)
        per_system[sysid] = {
            "kappa_center": float(np.nanmean(kappa[48:54, 48:54])),
            "kappa_ann_max": float(kappa_ann.max()),
            "crit_radius_pixels_proxy": rc,
            "gamma_M_inner": gammas["inner"],
            "gamma_M_at_crit": gam_at_crit,
            "gamma_M_outer": gammas["outer"],
            # mass-slope cross-check from deflections: M(<r) ~ r*alpha(r); local log slope
            "gamma_M_from_alpha": gamma_m_in_band(r, r * alpha_ann, 3.0, 48.0) - 1.0,
        }

    def summarize(key):
        vals = np.array([v[key] for v in per_system.values()
                         if v.get(key) is not None], dtype=float)
        if vals.size == 0:
            return None
        return {"n": int(vals.size), "median": float(np.median(vals)),
                "p16": float(np.percentile(vals, 16)), "p84": float(np.percentile(vals, 84)),
                "frac_within_0.25_of_1": float(np.mean(np.abs(vals - 1.0) <= 0.25))}

    out = {
        "script": "t41_v16_eclipse_model_slope_census",
        "deterministic_note": "deterministic: no RNG, no sampler; pure measurement of released maps",
        "pairing": "none used (geometry measurement; no amplitude constants imported)",
        "source": "Zenodo 10.5281/zenodo.19654904 catalogue_part_01.zip (753 systems; dr1_catalogue_v5_full)",
        "declared_limits": [
            "released maps come from SIE+shear automated models: kappa~r^-1 is model-imposed; "
            "this census is the BASELINE a real free-slope data refit must beat, not a free-slope fit",
            "data refit needs Euclid HQ VIS pixels, not present in the Zenodo record",
            "annulus averaging about grid centre; ellipticity/shear asymmetry ignored",
            "grid pixel units arbitrary (log slopes are scale-invariant); crit_radius is a proxy",
        ],
        "census": {k: summarize(k) for k in
                   ("gamma_M_inner", "gamma_M_at_crit", "gamma_M_outer", "gamma_M_from_alpha")},
        "per_system": per_system,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    def _coerce(o):
        if hasattr(o, "item"):
            return o.item()
        raise TypeError(f"unserializable {type(o)}")
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, default=_coerce)
    print("wrote", OUT_JSON)
    print(f"systems measured: {sum(1 for v in per_system.values() if 'error' not in v)} / {len(systems)}")
    for k, s in out["census"].items():
        if s:
            print(f"{k}: n={s['n']} median={s['median']:.3f} "
                  f"p16-p84={s['p16']:.3f}..{s['p84']:.3f} within0.25of1={s['frac_within_0.25_of_1']:.2f}")


if __name__ == "__main__":
    main()
