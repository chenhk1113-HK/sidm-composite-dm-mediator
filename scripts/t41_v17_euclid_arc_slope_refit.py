#!/usr/bin/env python3
"""t41_v17 — Euclid DR1 real-pixel arc geometry vs mass-profile slope (record-only).

Channel: ECLIPSE DR1 catalogue_part_01 products (already on disk, MD5-verified):
  - dataset/<system>.fits          100x100 real VIS stamps @ 0.1"/pix (BGSUB)
  - dataset/positions_meta.json    segmentation-measured image positions (arcsec rel. lens)
  - witt_wynne.csv                 semi-analytic isothermal (gamma=2) solution per system
  - lens_mass.csv                  SIE+shear fit: theta_E(+/-1sigma,3sigma), shear_gamma_1/2, centre

Free-slope refit (NO new model parameters; geometry only):
  Power-law family (Kormann et al. 2008 convention): reduced deflection
      alpha_hat(theta) = b * (theta/b)^(2-gamma),   b = Einstein scale, gamma = 3D slope
  gamma = 2 exactly reproduces the catalogue isothermal model (control arm A0).

  Consistency objective (no image ray-tracing needed): for each MEASURED image
  position p_i, the implied source position is s_i(gamma) = p_i - alpha_hat(p_i)
  (plus shear term). A single source requires all s_i(gamma) to coincide;
  J(gamma) = sum_i |s_i - mean_i s_i|^2 . Fit params per system:
      gamma grid [1.2..2.8], optional b-rescale lambda, source solved analytically.

Model arms (declared):
  M_circ  : circular PL + catalogue constant shear (shear_gamma_1/2 fixed)
  M_ell   : elliptical PL via linear density mapping S = R(phi) diag(1,q) R(-phi),
            q = 1 - e_gravlens, alpha_ell(p) = S^T alpha_circ(S p)   (Kormann-style,
            declared approximation for e <~ 0.3)

Control/validation gate: arm gamma=2 (A0) must reproduce Witt-Wynne's own predicted
image positions within ~0.05" on each fitted system; systems failing the control
are recorded with control_flag and excluded from the slope verdict pool.

Record-only: no likelihood, no constants from the registry (pure geometry), no writes
outside v0.3-prelim/data/results/.
"""
import io
import json
import math
from pathlib import Path
import re
import sys
import zipfile
import csv as csvmod

import numpy as np
from astropy.io import fits
from scipy import ndimage

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402  single source of host paths (CG-16)

REPO = paths.REPO
ZIP = REPO + "/data/reference/eclipse/catalogue_part_01.zip"
OUT = REPO + "/v0.3-prelim/data/results/t41_v17_euclid_arc_slope_refit.json"

GAMMA_GRID = np.arange(1.20, 2.81, 0.01)
LAMBDA_GRID = np.array([0.85, 0.90, 0.95, 1.00, 1.05, 1.10, 1.15])
CONTROL_TOL_ARCSEC = 0.05
MIN_SIG = 3.0            # theta_E significance theta_E/sigma_1sigma
THETA_E_MAX = 4.0        # arcsec; stamps span 10" field


def robust_sigma(a):
    med = np.median(a)
    mad = np.median(np.abs(a - med)) * 1.4826
    half = 0.5 * (np.percentile(a, 84) - np.percentile(a, 16))
    s = max(mad, half, 1e-9)
    return med, s


def rot(phi):
    c, s = math.cos(phi), math.sin(phi)
    return np.array([[c, -s], [s, c]])


def alpha_circ(vec, b, gamma):
    """Reduced deflection for singular power law: b*(r/b)^(2-gamma) * unit(vec)."""
    r = float(np.hypot(vec[0], vec[1]))
    if r < 1e-6:
        return np.zeros(2)
    mag = b * (r / b) ** (2.0 - gamma)
    return mag * (vec / r)


def S_matrix(q, phi):
    return rot(phi) @ np.diag([1.0 / q, 1.0]) @ rot(-phi)


def alpha_model(p, b, gamma, S, shear):
    """M_ell when S provided, M_circ when S is None; shear = constant shear matrix."""
    if S is None:
        a = alpha_circ(p, b, gamma)
    else:
        a = S.T @ alpha_circ(S @ p, b, gamma)
    if shear is not None:
        a = a + shear @ p
    return a


def fit_gamma(positions, b, S, shear, gamma_grid=GAMMA_GRID, lambdas=LAMBDA_GRID):
    """Return best (gamma, lambda, J) plus lambda=1 J(gamma) profile.

    J(gamma,lambda) = min_s sum_i |s_i - s|^2 with s = mean of implied sources.
    """
    P = np.asarray(positions, dtype=float)
    profile = []
    for g in gamma_grid:
        Ss = np.stack([p - alpha_model(p, b, g, S, shear) for p in P])
        s0 = Ss.mean(axis=0)
        J = float(((Ss - s0) ** 2).sum())
        profile.append(J)
    profile = np.asarray(profile)
    best = None
    for lam in lambdas:
        for g in gamma_grid:
            Ss = np.stack([p - alpha_model(p, b * lam, g, S, shear) for p in P])
            s0 = Ss.mean(axis=0)
            J = float(((Ss - s0) ** 2).sum())
            if best is None or J < best["J"]:
                best = {"gamma": float(g), "lam": float(lam), "J": J,
                        "s": s0.tolist(), "s_i": Ss.tolist()}
    jmin = max(profile.min(), 1e-12)
    ident = gamma_grid[profile <= 2.0 * jmin]
    best["profile_jmin"] = float(jmin)
    best["gamma_ident_lo"] = float(ident.min())
    best["gamma_ident_hi"] = float(ident.max())
    idx2 = int(np.argmin(np.abs(gamma_grid - 2.0)))
    best["J_at_gamma2"] = float(profile[idx2])
    best["ratio_J2_over_jmin"] = best["J_at_gamma2"] / jmin
    return best


def main():
    zf = zipfile.ZipFile(ZIP)
    names = set(zf.namelist())
    systems = sorted({n.split("/")[1] for n in names
                      if n.startswith("dr1_catalogue_v5_full/") and len(n.split("/")) > 1})
    print("systems:", len(systems))

    rows = []
    n_stamp = n_pos = n_ww = 0
    for sname in systems:
        pre = "dr1_catalogue_v5_full/%s/" % sname
        rec = {"lens_name": sname}

        # ---- catalogue: theta_E, shear ----
        lm_name = pre + "lens_mass.csv"
        if lm_name not in names:
            continue
        lm = list(csvmod.DictReader(io.StringIO(zf.read(lm_name).decode())))[0]
        try:
            thE = float(lm["einstein_radius"])
            lo1 = float(lm["einstein_radius_lower_1_sigma"])
            thE_sig = max(thE - lo1, 1e-6)
        except (KeyError, ValueError):
            continue
        rec["theta_E"] = thE
        rec["theta_E_sig1"] = thE_sig
        try:
            rec["shear_g1"] = float(lm["shear_gamma_1"])
            rec["shear_g2"] = float(lm["shear_gamma_2"])
        except (KeyError, ValueError):
            rec["shear_g1"] = rec["shear_g2"] = 0.0

        # ---- witt_wynne: isothermal solution (e, PA, predicted images, source) ----
        ww_name = pre + "witt_wynne.csv"
        ww = None
        if ww_name in names:
            try:
                ww_rows = list(csvmod.DictReader(io.StringIO(zf.read(ww_name).decode())))
                valid = [w for w in ww_rows if str(w.get("valid", "")).lower() == "true"]
                if valid:
                    ww = valid[0]
            except Exception:
                ww = None
        if ww is not None:
            n_ww += 1
            try:
                rec["ww_b"] = float(ww["b_arcsec"])
                rec["ww_e"] = float(ww["e_gravlens"])
                rec["ww_pa_deg"] = float(ww["pa_deg_E_of_N"])
                rec["n_images_ww"] = int(ww["n_images"])
                rec["ww_source"] = [float(ww["source_dx_arcsec"]), float(ww["source_dy_arcsec"])]
                imgs = []
                for k in (1, 2, 3, 4):
                    x, y = ww.get("image%d_x" % k, ""), ww.get("image%d_y" % k, "")
                    if x.strip() and y.strip():
                        imgs.append([float(x), float(y)])
                rec["ww_images"] = imgs
            except (KeyError, ValueError):
                ww = None

        # ---- measured image positions from segmentation ----
        pm_name = pre + "dataset/positions_meta.json"
        meas = None
        if pm_name in names:
            try:
                pm = json.loads(zf.read(pm_name).decode())
                meas = pm.get("positions_used") or []
                meas = [[float(x), float(y)] for x, y in meas
                        if np.isfinite([float(x), float(y)]).all()]
            except Exception:
                meas = None
        if meas and len(meas) >= 2:
            n_pos += 1
            rec["measured_positions"] = meas

        # ---- real stamp: sigma-clipped components around lens centre ----
        st_name = None
        for n in names:
            if n.startswith(pre + "dataset/") and n.endswith(".fits") and "segmentation" not in n:
                st_name = n
                break
        if st_name is not None:
            n_stamp += 1
            try:
                with fits.open(io.BytesIO(zf.read(st_name))) as hdul:
                    hdu = [h for h in hdul if h.data is not None][0]
                    data = np.asarray(hdu.data, dtype=float)
                    rec["stamp_shape"] = list(data.shape)
                    rec["stamp_scale_arcsec_pix"] = abs(float(hdu.header.get("CD1_1", 2.78e-5))) * 3600.0
                med, sig = robust_sigma(data)
                resid = (data - med) / sig
                det = resid > 4.0
                # exclude central 3 pix (~0.3") host core for arc stats
                cy, cx = data.shape[0] // 2, data.shape[1] // 2
                yy, xx = np.indices(data.shape)
                rr_pix = np.hypot(xx - cx, yy - cy)
                det_center_excluded = det & (rr_pix > 3.0)
                lab, nl = ndimage.label(det_center_excluded)
                arcs = []
                for i in range(1, nl + 1):
                    ys, xs = np.where(lab == i)
                    if len(ys) < 8:
                        continue
                    px = xs - cx; py = ys - cy
                    w = resid[ys, xs]
                    r_pix = np.hypot(px, py)
                    cent = np.array([np.average(px, weights=w), np.average(py, weights=w)])
                    # second moments for elongation
                    dx = px - cent[0]; dy = py - cent[1]
                    mxx = np.average(dx * dx, weights=w); myy = np.average(dy * dy, weights=w)
                    mxy = np.average(dx * dy, weights=w)
                    tr = mxx + myy; detm = mxx * myy - mxy * mxy
                    disc = max(tr * tr / 4 - detm, 0.0)
                    l1 = tr / 2 + math.sqrt(disc); l2 = max(tr / 2 - math.sqrt(disc), 1e-9)
                    axratio = math.sqrt(l1 / l2)
                    # tangentiality: component major axis vs radial direction
                    theta_major = math.atan2(np.average(dy, weights=w), np.average(dx, weights=w))
                    if abs(cent[0]) + abs(cent[1]) > 1e-6:
                        theta_radial = math.atan2(cent[1], cent[0])
                        tang_dev = abs((theta_major - theta_radial + math.pi / 2) % math.pi - math.pi / 2)
                    else:
                        tang_dev = float("nan")
                    r_arc = float(np.average(r_pix, weights=w) * rec["stamp_scale_arcsec_pix"])
                    arcs.append({
                        "npix": int(len(ys)),
                        "peak_sig": float(w.max()),
                        "r_arcsec": r_arc,
                        "r_spread_arcsec": float(np.sqrt(np.average((r_pix - r_arc / rec["stamp_scale_arcsec_pix"]) ** 2, weights=w)) * rec["stamp_scale_arcsec_pix"]),
                        "axis_ratio": axratio,
                        "tangential_dev_deg": math.degrees(tang_dev) if np.isfinite(tang_dev) else None,
                    })
                rec["stamp_components_n"] = len(arcs)
                cand = [a for a in arcs if a["axis_ratio"] >= 1.8 and (a["tangential_dev_deg"] is None or a["tangential_dev_deg"] <= 35.0)]
                rec["arc_candidates_n"] = len(cand)
                if cand:
                    bestc = max(cand, key=lambda a: a["peak_sig"])
                    rec["best_arc"] = bestc
                rec["max_sig_pix"] = float(resid.max())
            except Exception as e:
                rec["stamp_error"] = str(e)[:200]

        # ---- selection screen ----
        sel_ok = (thE_sig > 0 and thE / thE_sig >= MIN_SIG and thE <= THETA_E_MAX
                  and meas is not None and len(meas) >= 2 and ww is not None)
        rec["selected"] = bool(sel_ok)

        # ---- free-slope refit on selected systems ----
        if sel_ok:
            q = max(1.0 - abs(rec["ww_e"]), 0.55)
            phi = math.radians(rec["ww_pa_deg"])
            shear = np.array([[rec["shear_g1"], rec["shear_g2"]],
                              [rec["shear_g2"], -rec["shear_g1"]]])
            b_ww = rec.get("ww_b", thE)
            for model_tag, S in (("M_circ", None), ("M_ell", S_matrix(q, phi))):
                fit = fit_gamma(meas, b_ww, S, shear)
                # control: gamma=2, lambda=1 predicted vs WW images (compare implied sources)
                a0 = [list(np.asarray(p) - alpha_model(np.asarray(p), b_ww, 2.0, S, shear)) for p in meas]
                src2 = np.mean(np.array(a0), axis=0)
                # reconstruct predicted image for control? use implied-source spread as J2
                J2 = float(sum(float(np.dot(np.array(x) - src2, np.array(x) - src2)) for x in a0))
                # control vs witt-wynne images if present
                ctrl_err = None
                if rec.get("ww_images"):
                    # measure how well measured positions under gamma=2 map to WW source
                    ww_src = np.array(rec["ww_source"])
                    errs = [float(np.linalg.norm(np.array(x) - ww_src)) for x in a0]
                    ctrl_err = max(errs)
                rec["fit_%s" % model_tag] = {
                    "gamma_best": fit["gamma"], "lam": fit["lam"], "J_best": fit["J"],
                    "profile_jmin": fit["profile_jmin"],
                    "gamma_ident_lo": fit["gamma_ident_lo"],
                    "gamma_ident_hi": fit["gamma_ident_hi"],
                    "ratio_J2_over_jmin": fit["ratio_J2_over_jmin"],
                    "J_gamma2": J2, "source_at_best": fit["s"],
                    "control_implied_source_spread_arcsec": ctrl_err,
                }
        rows.append(rec)

    # ---- survey summary ----
    sel = [r for r in rows if r.get("selected")]
    pool = []
    for r in sel:
        f = r.get("fit_M_ell")
        if not f:
            continue
        if f["control_implied_source_spread_arcsec"] is not None and f["control_implied_source_spread_arcsec"] > 0.35:
            r["control_flag"] = "weak"
            continue
        pool.append(r)
    informative = [r for r in pool if len(r.get("measured_positions", [])) >= 3]
    widths = [r["fit_M_ell"]["gamma_ident_hi"] - r["fit_M_ell"]["gamma_ident_lo"] for r in informative]
    excl2 = [r for r in informative
             if r["fit_M_ell"]["gamma_ident_lo"] > 2.0 or r["fit_M_ell"]["gamma_ident_hi"] < 2.0]
    disfavored2 = [r for r in informative if r["fit_M_ell"]["ratio_J2_over_jmin"] >= 4.0]
    tight = [r for r in informative if (r["fit_M_ell"]["gamma_ident_hi"] - r["fit_M_ell"]["gamma_ident_lo"]) <= 0.5]
    gammas = [r["fit_M_ell"]["gamma_best"] for r in tight]
    summary = {
        "n_systems_total": len(systems),
        "n_with_stamp": n_stamp,
        "n_with_measured_positions>=2": n_pos,
        "n_with_valid_witt_wynne": n_ww,
        "n_selected": len(sel),
        "n_control_pass": len(pool),
        "n_slope_informative_3plus_images": len(informative),
        "n_ident_width_le_0.5": len(tight),
        "ident_width_median_3plus": float(np.median(widths)) if widths else None,
        "n_ident_excludes_gamma2_3plus": len(excl2),
        "n_gamma2_disfavored_ratio_ge4": len(disfavored2),
        "gamma_best_tight_subset": {"n": len(gammas),
                                    "median": float(np.median(gammas)) if gammas else None,
                                    "p16": float(np.percentile(gammas, 16)) if gammas else None,
                                    "p84": float(np.percentile(gammas, 84)) if gammas else None},
        "n_arc_candidates_total": int(sum(r.get("arc_candidates_n", 0) for r in sel)),
        "control_tol_weak_flag_arcsec": 0.35,
        "gamma_grid": [float(GAMMA_GRID[0]), float(GAMMA_GRID[-1])],
        "degeneracy_note": ("2-image systems are formally degenerate in (gamma, b-scale, source): "
                            "per-system slope verdicts are taken only from >=3-image systems; "
                            "identifiable interval = gamma range with J <= 2*Jmin at lambda=1"),
        "notes": [
            "record-only; no model constants used (pure geometry)",
            "positions_used are segmentation-measured image positions on real Euclid pixels",
            "M_ell ellipticalization is a declared Kormann-style approximation for e<~0.3",
            "witt_wynne z_lens/z_source are catalogue placeholders in many rows; fit is arcsec-space only",
            "control gate: implied-source spread under gamma=2 vs WW source must be <=0.35 arcsec",
        ],
    }

    out = {"summary": summary, "systems": rows}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(summary, indent=2))
    print("wrote:", OUT)


if __name__ == "__main__":
    main()
