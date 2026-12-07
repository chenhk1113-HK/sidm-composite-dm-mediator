#!/usr/bin/env python3
"""t41_v19 — full EPL forward-model free-slope refit on ECLIPSE real-pixel arc systems (record-only).

Replaces t41_v17's circular-power-law + Kormann-style linear ellipticity mapping with a
true elliptical power-law (EPL) lens + constant external shear, evaluated with lenstronomy.

Pool (inherited from t41_v17 results, no re-detection):
  selected=True AND control_flag None AND >=3 segmentation-measured image positions (n=126).

Model arms (declared):
  lens   : EPL (lenstronomy 'EPL': theta_E, e1, e2 free at fixed gamma; gamma profiled 1.05..2.95)
  A_fixed_shear : SHEAR fixed to catalogue lens_mass.csv gamma1/gamma2.
                  DECLARED CAVEAT: the catalogue shear comes from a gamma=2 (SIE+shear) fit,
                  so this arm can bias the slope profile — quantified by arm B.
  B_free_shear  : only for n_images>=4 systems: gamma1, gamma2 additionally free (|g|<=0.6),
                  start from catalogue values. Removes the shear anchoring assumption.

Objective (position-only, pure geometry, NO registry constants, no flux/source modelling):
  implied source beta_i = theta_i - alpha_EPL+shear(theta_i);  J = sum_i |beta_i - mean beta|^2
  (arcsec^2; catalogue publishes no per-image sigma, so J stays raw).
  Profile J(gamma) by minimizing the rest at each gamma (warm-started Nelder-Mead).

Interval & gates:
  identifiable interval = {gamma : J <= 2*Jmin}; gamma=2 is the catalogue isothermal control
  (grid contains 2.00 exactly).
  control2: rms of implied-source spread at gamma=2 (arm A) <= 0.35" (v17 weak-flag scale).
  grid-edge pinning is FLAGGED (gamma_pinned_lo/hi), not hidden — pinned minima are reported
  as "slope unidentifiable within the EPL family window", not as slope measurements.
  >=3 images (2-image systems are formally degenerate — excluded, as in v17).

Record-only: no likelihood ladder wiring, no new model parameters.
"""
import json
import math
import os
from pathlib import Path
import sys
import time

import numpy as np
from scipy.optimize import minimize

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402  single source of host paths (CG-16)

REPO = paths.REPO
IN17 = REPO + "/v0.3-prelim/data/results/t41_v17_euclid_arc_slope_refit.json"
OUT = os.environ.get("T41_OUT") or REPO + "/v0.3-prelim/data/results/t41_v19_epl_free_slope_refit.json"

from lenstronomy.LensModel.lens_model import LensModel

GAMMA_COARSE = np.round(np.arange(1.05, 2.951, 0.05), 3)   # contains 2.00 exactly
GAMMA_FINE = 0.01
GAMMA_LO, GAMMA_HI = float(GAMMA_COARSE.min()), float(GAMMA_COARSE.max())
CONTROL_RMS_TOL = 0.35
E_MAX = 0.6                     # |e1|,|e2| bound
SHEAR_MAX = 0.6                 # arm B |gamma1|,|gamma2| bound
PENALTY = 1e9


def make_lens():
    return LensModel(lens_model_list=["EPL", "SHEAR"])


def obj(lens, positions, thE, e1, e2, gamma, shear):
    if not np.isfinite([thE, e1, e2, gamma, shear[0], shear[1]]).all():
        return PENALTY
    if thE <= 0.05 or abs(e1) > E_MAX or abs(e2) > E_MAX or abs(shear[0]) > SHEAR_MAX or abs(shear[1]) > SHEAR_MAX:
        return PENALTY
    kwargs = [{"theta_E": float(thE), "gamma": float(gamma), "e1": float(e1), "e2": float(e2)},
              {"gamma1": float(shear[0]), "gamma2": float(shear[1])}]
    xs = np.array([p[0] for p in positions])
    ys = np.array([p[1] for p in positions])
    bx, by = lens.ray_shooting(xs, ys, kwargs)
    b = np.stack([bx, by], axis=1)
    if not np.isfinite(b).all():
        return PENALTY
    s0 = b.mean(axis=0)
    return float(((b - s0) ** 2).sum())


def optimize_at(lens, positions, gamma, starts, thE_lo, thE_hi, shear0, free_shear):
    """Minimize (theta_E,e1,e2[,gamma1,gamma2]) at fixed gamma -> sorted [(J, params)].
    params vector: arm A 3-dim; arm B 5-dim (theta_E,e1,e2,g1,g2)."""
    out = []
    for st in starts:
        st = list(st)
        def f(q):
            q = list(q)
            if q[0] < thE_lo or q[0] > thE_hi:
                return PENALTY
            if free_shear:
                return obj(lens, positions, q[0], q[1], q[2], gamma, (q[3], q[4]))
            return obj(lens, positions, q[0], q[1], q[2], gamma, shear0)
        r = minimize(f, np.array(st), method="Nelder-Mead",
                     options={"maxiter": 160, "xatol": 2e-4, "fatol": 1e-8})
        J = float(r.fun) if np.isfinite(r.fun) else PENALTY
        out.append((J, [float(x) for x in r.x]))
    out.sort(key=lambda t: t[0])
    return out


def initial_starts(rec, free_shear):
    thE = rec["theta_E"]
    sig = max(rec.get("theta_E_sig1", 0.1), 1e-6)
    thE0 = rec.get("ww_b") or thE
    thE0 = min(max(thE0, thE - 3 * sig), thE + 3 * sig)
    e = rec.get("ww_e") or 0.0
    e = min(max(e, 0.0), 0.5)
    pa = rec.get("ww_pa_deg")
    g1 = float(rec.get("shear_g1", 0.0) or 0.0)
    g2 = float(rec.get("shear_g2", 0.0) or 0.0)
    extra = (g1, g2) if free_shear else ()
    starts = [(thE0, 0.0, 0.0) + extra]
    if pa is not None:
        phi = math.radians(90.0 - float(pa))
        for ee, ph in ((e, phi), (-e, phi), (e, phi + math.pi / 2), (-e, phi + math.pi / 2)):
            starts.append((thE0, ee * math.cos(2 * ph), ee * math.sin(2 * ph)) + extra)
    return starts


def profile_gamma(lens, positions, shear0, thE_lo, thE_hi, free_shear, starts0):
    """Return derived dict for one arm."""
    res2 = optimize_at(lens, positions, 2.0, starts0, thE_lo, thE_hi, shear0, free_shear)
    prof = {}
    warm = [p for J, p in res2[:2]]
    for g in GAMMA_COARSE:
        res = optimize_at(lens, positions, float(g), warm, thE_lo, thE_hi, shear0, free_shear)
        prof[float(g)] = res[0][0]
        warm = [p for J, p in res[:2]]
    gs = np.array(sorted(prof))
    Js = np.array([prof[g] for g in gs])
    jmin_c = float(Js.min())
    fine_mask = Js <= 3.0 * max(jmin_c, 1e-12)
    lo_r, hi_r = float(gs[fine_mask].min()), float(gs[fine_mask].max())
    if hi_r - lo_r <= 2.0:  # cap refinement span
        warm_fine = list(warm)
        g = lo_r
        while g <= hi_r + 1e-9:
            if round(g, 4) not in prof:
                res = optimize_at(lens, positions, g, warm_fine, thE_lo, thE_hi, shear0, free_shear)
                prof[round(g, 4)] = res[0][0]
                warm_fine = [p for J, p in res[:2]]
            g = round(g + GAMMA_FINE, 4)
    gs = np.array(sorted(prof))
    Js = np.array([prof[g] for g in gs])
    i_best = int(np.argmin(Js))
    jmin = float(Js[i_best])
    ident = gs[Js <= 2.0 * jmin]
    J2 = float(prof[2.0])
    g_best = float(gs[i_best])
    warm_b = [p for p in warm if len(p) == len(starts0[0])] or [list(starts0[0])]
    resb = optimize_at(lens, positions, g_best, [warm_b[0]], thE_lo, thE_hi, shear0, free_shear)[0]
    derived = {
        "gamma_best": g_best,
        "theta_E_best": resb[1][0], "e1_best": resb[1][1], "e2_best": resb[1][2],
        "Jmin": jmin, "J_at_gamma2": J2,
        "ratio_J2_over_jmin": J2 / max(jmin, 1e-12),
        "gamma_ident_lo": float(ident.min()), "gamma_ident_hi": float(ident.max()),
        "gamma_ident_width": float(ident.max() - ident.min()),
        "gamma2_in_ident": bool(ident.min() <= 2.0 <= ident.max()),
        "gamma_pinned_lo": bool(g_best <= GAMMA_LO + 1e-9),
        "gamma_pinned_hi": bool(g_best >= GAMMA_HI - 1e-9),
    }
    if free_shear:
        derived["shear_g1_best"], derived["shear_g2_best"] = resb[1][3], resb[1][4]
    return derived


def arm_summary(rows, arm_key, require_control=False):
    sel = []
    for r in rows:
        d = r.get(arm_key)
        if not d:
            continue
        if require_control and not r.get("control2_pass"):
            continue
        sel.append(d)
    if not sel:
        return {"n": 0}
    gb = np.array([d["gamma_best"] for d in sel])
    w = np.array([d["gamma_ident_width"] for d in sel])
    tight = [d for d in sel if d["gamma_ident_width"] <= 0.5 and not d["gamma_pinned_lo"] and not d["gamma_pinned_hi"]]
    return {
        "n": len(sel),
        "n_ident_excludes_gamma2": sum(1 for d in sel if not d["gamma2_in_ident"]),
        "n_gamma2_disfavored_ratio_ge4": sum(1 for d in sel if d["ratio_J2_over_jmin"] >= 4.0),
        "n_pinned_at_grid_edge": sum(1 for d in sel if d["gamma_pinned_lo"] or d["gamma_pinned_hi"]),
        "n_ident_width_le_0.5_unpinned": len(tight),
        "ident_width_median": float(np.median(w)),
        "gamma_best_median": float(np.median(gb)),
        "gamma_best_p16": float(np.percentile(gb, 16)),
        "gamma_best_p84": float(np.percentile(gb, 84)),
        "gamma_best_tight_subset": {"n": len(tight),
                                    "median": float(np.median([d["gamma_best"] for d in tight])) if tight else None,
                                    "p16": float(np.percentile([d["gamma_best"] for d in tight], 16)) if tight else None,
                                    "p84": float(np.percentile([d["gamma_best"] for d in tight], 84)) if tight else None},
    }


def main():
    t0 = time.time()
    r17 = json.load(open(IN17, encoding="utf-8"))
    pool = [s for s in r17["systems"]
            if s.get("selected") and s.get("control_flag") is None
            and len(s.get("measured_positions") or []) >= 3]
    lim = int(os.environ.get("T41_LIMIT", "0") or 0)
    if lim:
        pool = pool[:lim]
    print("EPL pool (v17 slope-informative):", len(pool))

    lens = make_lens()
    rows = []
    for i, rec in enumerate(pool):
        positions = [list(map(float, p)) for p in rec["measured_positions"]]
        shear0 = (float(rec.get("shear_g1", 0.0) or 0.0), float(rec.get("shear_g2", 0.0) or 0.0))
        thE = rec["theta_E"]
        sig = max(rec.get("theta_E_sig1", 0.1), 1e-6)
        pad = max(3 * sig, 0.4)
        thE_lo, thE_hi = max(0.2, thE - pad), thE + pad

        dA = profile_gamma(lens, positions, shear0, thE_lo, thE_hi,
                           free_shear=False, starts0=initial_starts(rec, False))
        n_img = len(positions)
        dB = None
        if n_img >= 4:
            dB = profile_gamma(lens, positions, shear0, thE_lo, thE_hi,
                               free_shear=True, starts0=initial_starts(rec, True))
        dA["rms_best_arcsec"] = math.sqrt(dA["Jmin"] / n_img)
        dA["rms_gamma2_arcsec"] = math.sqrt(dA["J_at_gamma2"] / n_img)
        if dB:
            dB["rms_best_arcsec"] = math.sqrt(dB["Jmin"] / n_img)
            dB["rms_gamma2_arcsec"] = math.sqrt(dB["J_at_gamma2"] / n_img)

        row = {
            "lens_name": rec["lens_name"],
            "n_images": n_img,
            "theta_E_cat": thE, "theta_E_sig1": sig,
            "shear_g1_cat": shear0[0], "shear_g2_cat": shear0[1],
            "armA_fixed_shear": dA,
            "armB_free_shear": dB,
            "control2_pass": bool(dA["rms_gamma2_arcsec"] <= CONTROL_RMS_TOL),
        }
        rows.append(row)
        if (i + 1) % 20 == 0:
            print("done %d/%d (%.0fs)" % (i + 1, len(pool), time.time() - t0), flush=True)

    n4 = sum(1 for r in rows if r["armB_free_shear"])
    # shear-anchoring sensitivity: systems where arm B (no gamma=2-tied shear) re-admits gamma=2
    readmit = sum(1 for r in rows if r["armB_free_shear"]
                  and not r["armA_fixed_shear"]["gamma2_in_ident"]
                  and r["armB_free_shear"]["gamma2_in_ident"])
    summary = {
        "pool_n": len(rows),
        "armA_controlpass": arm_summary(rows, "armA_fixed_shear", require_control=True),
        "armA_all": arm_summary(rows, "armA_fixed_shear"),
        "armB": arm_summary(rows, "armB_free_shear"),
        "n_images_ge4_with_armB": n4,
        "n_armA_excludes_gamma2_but_armB_readmits": readmit,
        "declared": {
            "model": "lenstronomy EPL + SHEAR; free (theta_E,e1,e2) at fixed gamma; gamma profiled 1.05-2.95 (grid contains 2.00)",
            "arms": "A: shear fixed to catalogue (itself a gamma=2 SIE+shear fit -> possible slope bias); B: shear also free, n_images>=4 only",
            "pool": "t41_v17 slope-informative pool (>=3 real-pixel images, control-pass)",
            "objective": "implied-source spread J in raw arcsec^2 (no published per-image sigma)",
            "interval_rule": "identifiable = {gamma: J <= 2*Jmin}; coarse 0.05 grid, refined at 0.01 where J<=3*Jmin (span capped 2.0)",
            "pinning": "minima at grid edges (1.05/2.95) flagged; pinned systems are slope-UNINFORMATIVE, not measurements",
            "control2": "arm A rms at gamma=2 <= 0.35 arcsec (v17 weak-flag scale)",
        },
        "v17_comparison": {
            "v17_n_ident_excludes_gamma2": r17["summary"]["n_ident_excludes_gamma2_3plus"],
            "v17_n_gamma2_disfavored_ratio_ge4": r17["summary"]["n_gamma2_disfavored_ratio_ge4"],
            "v17_gamma_best_tight_median": r17["summary"]["gamma_best_tight_subset"]["median"],
            "v17_ident_width_median": r17["summary"]["ident_width_median_3plus"],
        },
        "runtime_s": time.time() - t0,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "systems": rows}, f, indent=1)
    print(json.dumps(summary, indent=1))
    print("T41_V19_DONE")


if __name__ == "__main__":
    main()
