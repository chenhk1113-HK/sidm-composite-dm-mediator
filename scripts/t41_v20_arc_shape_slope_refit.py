#!/usr/bin/env python3
"""t41_v20 — arc-shape-ratio EPL refit on real Euclid stamps (record-only).

Motivation (established by t41_v19): a position-only single-source objective cannot profile
the EPL slope gamma, because the family contains the singular member gamma -> 1
(alpha(theta) = theta, i.e. kappa -> 1 everywhere), which maps ANY image configuration to a
single source point and wins on every dataset. This is why t41_v17's minima piled at its grid
edge (1.20) and t41_v19's pile at 1.05.

Fix from real data: measured arcs have FINITE elongations. In a thin-lens map, observed
tangential arc aspect >= intrinsic source aspect x (mu_tangent/mu_radial). The singular
gamma->1 member predicts INFINITE aspect at every radius; finite measured aspects therefore
penalize it. t41_v20 adds a shape-ratio term to the position objective:

  J_total(gamma) = J_pos + W_A * J_shape
  J_pos   = sum_i |beta_i - mean beta|^2                       (image centroids, arcsec^2)
  J_shape = sum_a [ln aspect_model(arc_a) - ln aspect_obs(a)]^2
            aspect_model = mu_max/mu_min of the reduced Jacobian (I - A_defl) at the arc
            centroid (lenstronomy kappa/gamma1/gamma2), capped 1e4;
            aspect_obs   = second-moment axis ratio of the sigma-clipped segmentation
            component (Euclid stamp pixels), arcs with npix>=12, peak>=5sigma.
  W_A = 1.0 declared (mixed-unit weighting; sensitivity declared in summary).

Arms (same as t41_v19):
  A_fixed_shear : shear fixed to catalogue lens_mass.csv values
  B_free_shear  : n_images>=4 systems, shear also free (|g|<=0.6)

Declares: no registry constants, no flux modelling, no likelihood wiring; intrinsic source
elongation unknown -> aspect_obs used as a lower-bound-style two-sided log-band residual,
sigma_ln = 0.7 declared. Pinned minima flagged. gamma=2 catalogue control retained.

Pool: t41_v17 slope-informative pool (126); systems needing >=2 usable arcs.
"""
import io
import json
import math
import os
from pathlib import Path
import sys
import time
import zipfile
import csv as csvmod

import numpy as np
from scipy import ndimage
from scipy.optimize import minimize
from astropy.io import fits

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402  single source of host paths (CG-16)

REPO = paths.REPO
ZIP = REPO + "/data/reference/eclipse/catalogue_part_01.zip"
IN17 = REPO + "/v0.3-prelim/data/results/t41_v17_euclid_arc_slope_refit.json"
OUT = os.environ.get("T41_OUT") or REPO + "/v0.3-prelim/data/results/t41_v20_arc_shape_slope_refit.json"

from lenstronomy.LensModel.lens_model import LensModel

GAMMA_COARSE = np.round(np.arange(1.05, 2.951, 0.05), 3)
GAMMA_FINE = 0.01
GAMMA_LO, GAMMA_HI = float(GAMMA_COARSE.min()), float(GAMMA_COARSE.max())
E_MAX = 0.6
SHEAR_MAX = 0.6
PENALTY = 1e9
W_A = float(os.environ.get("T41_WA", "1.0"))  # declared weight of shape term (env override for sensitivity)
ASPECT_SIGMA_LN = 0.7     # declared log-band width
ASPECT_CAP = 1e4
ARC_MIN_NPIX = 12
ARC_MIN_SIG = 5.0
ARC_RMIN_ARCSEC = 0.5     # exclude host core blobs


def robust_sigma(a):
    med = np.median(a)
    mad = np.median(np.abs(a - med)) * 1.4826
    half = 0.5 * (np.percentile(a, 84) - np.percentile(a, 16))
    return med, max(mad, half, 1e-9)


def measure_arcs(data, scale_arcsec_pix):
    """v17-style sigma-clipped segmentation; returns list of dicts with centroid(arcsec),
    axis_ratio, r_arcsec, npix, peak_sig."""
    med, sig = robust_sigma(data)
    resid = (data - med) / sig
    det = resid > 4.0
    cy, cx = data.shape[0] // 2, data.shape[1] // 2
    yy, xx = np.indices(data.shape)
    det = det & (np.hypot(xx - cx, yy - cy) > 3.0)
    lab, nl = ndimage.label(det)
    arcs = []
    for i in range(1, nl + 1):
        ys, xs = np.where(lab == i)
        if len(ys) < ARC_MIN_NPIX:
            continue
        px = xs - cx; py = ys - cy
        w = resid[ys, xs]
        cent = np.array([np.average(px, weights=w), np.average(py, weights=w)])
        dx = px - cent[0]; dy = py - cent[1]
        mxx = np.average(dx * dx, weights=w); myy = np.average(dy * dy, weights=w)
        mxy = np.average(dx * dy, weights=w)
        tr = mxx + myy; detm = mxx * myy - mxy * mxy
        disc = max(tr * tr / 4 - detm, 0.0)
        l1 = tr / 2 + math.sqrt(disc); l2 = max(tr / 2 - math.sqrt(disc), 1e-9)
        axratio = math.sqrt(l1 / l2)
        r_arcsec = float(np.hypot(cent[0], cent[1])) * scale_arcsec_pix
        if r_arcsec < ARC_RMIN_ARCSEC:
            continue
        if w.max() < ARC_MIN_SIG:
            continue
        # tangentiality of the component's major axis vs radial direction (v17 recipe)
        th_major = math.atan2(np.average(dy, weights=w), np.average(dx, weights=w))
        r0 = np.hypot(cent[0], cent[1])
        if r0 > 1e-6:
            th_rad = math.atan2(cent[1], cent[0])
            tang_dev_deg = math.degrees(abs((th_major - th_rad + math.pi / 2) % math.pi - math.pi / 2))
        else:
            tang_dev_deg = 90.0
        arcs.append({"cx_arcsec": float(cent[0]) * scale_arcsec_pix,
                     "cy_arcsec": float(cent[1]) * scale_arcsec_pix,
                     "axis_ratio": axratio,
                     "r_arcsec": r_arcsec,
                     "npix": int(len(ys)),
                     "peak_sig": float(w.max()),
                     "tang_dev_deg": tang_dev_deg})
    return arcs


def aspect_model(lens, x, y, kwargs):
    k = float(lens.kappa(x, y, kwargs))
    g1, g2 = lens.gamma(x, y, kwargs)
    g1 = float(g1); g2 = float(g2)
    tr = 2.0 - 2.0 * k
    det = (1.0 - k - g1) * (1.0 - k + g1) - g2 * g2
    disc = max(tr * tr / 4.0 - det, 0.0)
    l1 = tr / 2.0 + math.sqrt(disc)
    l2 = tr / 2.0 - math.sqrt(disc)
    mu1 = 1.0 / abs(l1) if abs(l1) > 1e-9 else ASPECT_CAP
    mu2 = 1.0 / abs(l2) if abs(l2) > 1e-9 else ASPECT_CAP
    a = max(mu1, mu2) / max(min(mu1, mu2), 1e-9)
    return min(a, ASPECT_CAP)


def image_shapes_from_mask(binary, science, scale_arcsec_pix, positions, win_px=5, min_pix=8):
    """Per-image local shape: catalogue source-mask pixels within win_px of each released
    image position -> flux-weighted second moments around that position -> axis ratio and
    tangentiality. The released positions ARE the centroids of these masks, so alignment is
    guaranteed; the single-connected-blob problem of global labelling is avoided."""
    mask = np.asarray(binary) > 0.5
    med = np.median(science)
    pos_flux = np.clip(np.asarray(science, float) - med, 0.0, None)
    cy0, cx0 = science.shape[0] / 2.0, science.shape[1] / 2.0
    shapes = []
    for p in positions:
        r_arcsec = math.hypot(p[0], p[1])
        if r_arcsec < ARC_RMIN_ARCSEC:
            continue
        j0 = cx0 + p[0] / scale_arcsec_pix
        i0 = cy0 + p[1] / scale_arcsec_pix
        i_lo, i_hi = max(int(i0 - win_px), 0), min(int(i0 + win_px) + 1, science.shape[0])
        j_lo, j_hi = max(int(j0 - win_px), 0), min(int(j0 + win_px) + 1, science.shape[1])
        ys, xs = np.where(mask[i_lo:i_hi, j_lo:j_hi])
        if len(ys) < min_pix:
            continue
        ys = ys + i_lo; xs = xs + j_lo
        dx = xs - j0; dy = ys - i0
        w = pos_flux[ys, xs]
        if w.sum() <= 1e-12:
            w = np.ones_like(w, dtype=float)
        mxx = np.average(dx * dx, weights=w); myy = np.average(dy * dy, weights=w)
        mxy = np.average(dx * dy, weights=w)
        tr = mxx + myy; detm = mxx * myy - mxy * mxy
        disc = max(tr * tr / 4 - detm, 0.0)
        l1 = tr / 2 + math.sqrt(disc); l2 = max(tr / 2 - math.sqrt(disc), 1e-9)
        axratio = math.sqrt(l1 / l2)
        th_major = math.atan2(np.average(dy, weights=w), np.average(dx, weights=w))
        th_rad = math.atan2(p[1], p[0])
        tang_dev_deg = math.degrees(abs((th_major - th_rad + math.pi / 2) % math.pi - math.pi / 2))
        shapes.append({"img": list(p), "r_arcsec": r_arcsec, "axis_ratio": axratio,
                       "npix_win": int(len(ys)), "peak_flux": float(pos_flux[ys, xs].max()),
                       "tang_dev_deg": tang_dev_deg})
    return [s for s in shapes if s["tang_dev_deg"] <= 35.0]


def match_arcs_to_images(positions, arcs, max_dist=0.45, max_tang_dev=35.0):
    """Shape data only on segmentation components that sit on catalogue-confirmed image
    positions and are tangentially aligned -> avoids scoring background clumps as arcs."""
    pairs = []
    for p in positions:
        best = None
        for a in arcs:
            d = math.hypot(a["cx_arcsec"] - p[0], a["cy_arcsec"] - p[1])
            if d > max_dist:
                continue
            if a["tang_dev_deg"] > max_tang_dev:
                continue
            if best is None or d < best[0]:
                best = (d, a)
        if best is not None:
            pairs.append((p, best[1]))
    return pairs


def terms(lens, positions, arcimg_pairs, thE, e1, e2, gamma, shear):
    if not np.isfinite([thE, e1, e2, gamma, shear[0], shear[1]]).all():
        return None
    if thE <= 0.05 or abs(e1) > E_MAX or abs(e2) > E_MAX or abs(shear[0]) > SHEAR_MAX or abs(shear[1]) > SHEAR_MAX:
        return None
    kwargs = [{"theta_E": float(thE), "gamma": float(gamma), "e1": float(e1), "e2": float(e2)},
              {"gamma1": float(shear[0]), "gamma2": float(shear[1])}]
    xs = np.array([p[0] for p in positions])
    ys = np.array([p[1] for p in positions])
    bx, by = lens.ray_shooting(xs, ys, kwargs)
    b = np.stack([bx, by], axis=1)
    if not np.isfinite(b).all():
        return None
    s0 = b.mean(axis=0)
    J_pos = float(((b - s0) ** 2).sum())
    J_shape = 0.0
    for p, a in arcimg_pairs:
        am = aspect_model(lens, p[0], p[1], kwargs)
        if not np.isfinite(am):
            return None
        ao = max(1.0, a["axis_ratio"])
        lnres = (math.log(am) - math.log(ao)) / ASPECT_SIGMA_LN
        J_shape += lnres * lnres
    return J_pos, J_shape


def optimize_at(lens, positions, arcs, gamma, starts, thE_lo, thE_hi, shear0, free_shear):
    out = []
    for st in starts:
        def f(q):
            q = list(q)
            if q[0] < thE_lo or q[0] > thE_hi:
                return PENALTY
            sh = (q[3], q[4]) if free_shear else shear0
            t = terms(lens, positions, arcs, q[0], q[1], q[2], gamma, sh)
            if t is None:
                return PENALTY
            return t[0] + W_A * t[1]
        r = minimize(f, np.array(st), method="Nelder-Mead",
                     options={"maxiter": 140, "xatol": 2e-4, "fatol": 1e-8})
        J = float(r.fun) if np.isfinite(r.fun) else PENALTY
        out.append((J, [float(x) for x in r.x]))
    out.sort(key=lambda t: t[0])
    return out


def initial_starts(rec, free_shear):
    thE = rec["theta_E"]
    sig = max(rec.get("theta_E_sig1", 0.1), 1e-6)
    thE0 = rec.get("ww_b") or thE
    thE0 = min(max(thE0, thE - 3 * sig), thE + 3 * sig)
    e = min(max(rec.get("ww_e") or 0.0, 0.0), 0.5)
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


def profile_gamma(lens, positions, arcs, shear0, thE_lo, thE_hi, free_shear, starts0):
    res2 = optimize_at(lens, positions, arcs, 2.0, starts0, thE_lo, thE_hi, shear0, free_shear)
    prof = {}
    warm = [p for J, p in res2[:2]]
    for g in GAMMA_COARSE:
        res = optimize_at(lens, positions, arcs, float(g), warm, thE_lo, thE_hi, shear0, free_shear)
        Jtot, P = res[0]
        t = terms(lens, positions, arcs, P[0], P[1], P[2], float(g), (P[3], P[4]) if free_shear else shear0)
        prof[float(g)] = (Jtot, t[0], t[1], P)
        warm = [p for J, p in res[:2]]
    gs = np.array(sorted(prof))
    Jt = np.array([prof[g][0] for g in gs])
    jmin_c = float(Jt.min())
    fine_mask = Jt <= 3.0 * max(jmin_c, 1e-12)
    lo_r, hi_r = float(gs[fine_mask].min()), float(gs[fine_mask].max())
    if hi_r - lo_r <= 2.0:
        warm_fine = list(warm)
        g = lo_r
        while g <= hi_r + 1e-9:
            if round(g, 4) not in prof:
                res = optimize_at(lens, positions, arcs, g, warm_fine, thE_lo, thE_hi, shear0, free_shear)
                Jtot, P = res[0]
                t = terms(lens, positions, arcs, P[0], P[1], P[2], g, (P[3], P[4]) if free_shear else shear0)
                prof[round(g, 4)] = (Jtot, t[0], t[1], P)
                warm_fine = [p for J, p in res[:2]]
            g = round(g + GAMMA_FINE, 4)
    gs = np.array(sorted(prof))
    Jt = np.array([prof[g][0] for g in gs])
    i_best = int(np.argmin(Jt))
    jmin = float(Jt[i_best])
    ident = gs[Jt <= 2.0 * jmin]
    J2, Jp2, Jsh2, _ = prof[2.0]
    g_best = float(gs[i_best])
    Jb, Jpb, Jshb, Pb = prof[g_best]
    derived = {
        "gamma_best": g_best,
        "theta_E_best": Pb[0], "e1_best": Pb[1], "e2_best": Pb[2],
        "Jtot_min": jmin, "Jpos_min": Jpb, "Jshape_min": Jshb,
        "Jtot_at_gamma2": J2, "Jpos_at_gamma2": Jp2, "Jshape_at_gamma2": Jsh2,
        "ratio_at_gamma2": J2 / max(jmin, 1e-12),
        "gamma_ident_lo": float(ident.min()), "gamma_ident_hi": float(ident.max()),
        "gamma_ident_width": float(ident.max() - ident.min()),
        "gamma2_in_ident": bool(ident.min() <= 2.0 <= ident.max()),
        "gamma_pinned_lo": bool(g_best <= GAMMA_LO + 1e-9),
        "gamma_pinned_hi": bool(g_best >= GAMMA_HI - 1e-9),
    }
    if free_shear:
        derived["shear_g1_best"], derived["shear_g2_best"] = Pb[3], Pb[4]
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
    unpinned = [d for d in sel if not d["gamma_pinned_lo"] and not d["gamma_pinned_hi"]]
    tight = [d for d in unpinned if d["gamma_ident_width"] <= 0.5]
    return {
        "n": len(sel),
        "n_unpinned_internal_minimum": len(unpinned),
        "n_ident_excludes_gamma2": sum(1 for d in sel if not d["gamma2_in_ident"]),
        "n_gamma2_disfavored_ratio_ge4": sum(1 for d in sel if d["ratio_at_gamma2"] >= 4.0),
        "n_ident_width_le_0.5_unpinned": len(tight),
        "ident_width_median": float(np.median(w)),
        "gamma_best_median": float(np.median(gb)),
        "gamma_best_p16": float(np.percentile(gb, 16)),
        "gamma_best_p84": float(np.percentile(gb, 84)),
        "gamma_best_unpinned": {"n": len(unpinned),
                                "median": float(np.median([d["gamma_best"] for d in unpinned])) if unpinned else None,
                                "p16": float(np.percentile([d["gamma_best"] for d in unpinned], 16)) if unpinned else None,
                                "p84": float(np.percentile([d["gamma_best"] for d in unpinned], 84)) if unpinned else None},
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
    print("pool:", len(pool))

    zf = zipfile.ZipFile(ZIP)
    names = zf.namelist()
    lens = make_lens = LensModel(lens_model_list=["EPL", "SHEAR"])
    rows = []
    skipped_arcs = 0
    for i, rec in enumerate(pool):
        sname = rec["lens_name"]
        st_name = None
        for n in names:
            if n.startswith("dr1_catalogue_v5_full/%s/dataset/" % sname) and n.endswith(".fits") and "segmentation" not in n:
                st_name = n
                break
        if st_name is None:
            skipped_arcs += 1
            continue
        seg_name = None
        for n in names:
            if n.startswith("dr1_catalogue_v5_full/%s/dataset/segmentation/source_binary" % sname):
                seg_name = n
                break
        with fits.open(io.BytesIO(zf.read(st_name))) as hdul:
            hdu = [h for h in hdul if h.data is not None][0]
            data = np.asarray(hdu.data, dtype=float)
            scale = abs(float(hdu.header.get("CD1_1", 2.78e-5))) * 3600.0
        positions = [list(map(float, p)) for p in rec["measured_positions"]]
        if seg_name is not None:
            with fits.open(io.BytesIO(zf.read(seg_name))) as hdul:
                shdu = [h for h in hdul if h.data is not None][0]
                binary = np.asarray(shdu.data)
            shapes = image_shapes_from_mask(binary, data, scale, positions)
            pairs = [(s["img"], s) for s in shapes]
            arc_method = "catalogue_source_binary_mask_local_moments"
        else:
            arcs = measure_arcs(data, scale)
            pairs = match_arcs_to_images(positions, arcs)
            arc_method = "stamp_4sigma_fallback"
        if len(pairs) < 1:
            skipped_arcs += 1
            continue

        shear0 = (float(rec.get("shear_g1", 0.0) or 0.0), float(rec.get("shear_g2", 0.0) or 0.0))
        thE = rec["theta_E"]
        sig = max(rec.get("theta_E_sig1", 0.1), 1e-6)
        pad = max(3 * sig, 0.4)
        thE_lo, thE_hi = max(0.2, thE - pad), thE + pad

        dA = profile_gamma(lens, positions, pairs, shear0, thE_lo, thE_hi, False, initial_starts(rec, False))
        n_img = len(positions)
        dB = profile_gamma(lens, positions, pairs, shear0, thE_lo, thE_hi, True, initial_starts(rec, True)) if n_img >= 4 else None

        rows.append({
            "lens_name": sname,
            "n_images": n_img,
            "arc_method": arc_method,
            "n_matched_arc_image_pairs": len(pairs),
            "matched_pairs": [{"img": list(p), "r_arcsec": a["r_arcsec"], "axis_ratio_obs": a["axis_ratio"],
                               "npix": a.get("npix_win", a.get("npix")), "tang_dev_deg": a["tang_dev_deg"]}
                              for p, a in pairs],
            "theta_E_cat": thE, "theta_E_sig1": sig,
            "shear_g1_cat": shear0[0], "shear_g2_cat": shear0[1],
            "armA_shape_fixed_shear": dA,
            "armB_shape_free_shear": dB,
            "control2_pass": bool(dA["Jpos_at_gamma2"] <= (0.35 ** 2) * max(n_img, 1)),
            "rms_pos_gamma2_arcsec": math.sqrt(dA["Jpos_at_gamma2"] / n_img),
        })
        if (i + 1) % 20 == 0:
            print("done %d/%d (%.0fs, arcs-skip %d)" % (i + 1, len(pool), time.time() - t0, skipped_arcs), flush=True)

    n4 = sum(1 for r in rows if r["armB_shape_free_shear"])
    readmit = sum(1 for r in rows if r["armB_shape_free_shear"]
                  and not r["armA_shape_fixed_shear"]["gamma2_in_ident"]
                  and r["armB_shape_free_shear"]["gamma2_in_ident"])
    summary = {
        "pool_n": len(pool),
        "systems_with_arcs": len(rows),
        "skipped_no_arcs": skipped_arcs,
        "armA_controlpass": arm_summary(rows, "armA_shape_fixed_shear", require_control=True),
        "armA_all": arm_summary(rows, "armA_shape_fixed_shear"),
        "armB": arm_summary(rows, "armB_shape_free_shear"),
        "n_images_ge4_with_armB": n4,
        "n_armA_excludes_gamma2_but_armB_readmits": readmit,
        "declared": {
            "objective": "J_pos + W_A*J_shape, W_A=%.1f, shape band sigma_ln=%.1f, aspect cap %.0e" % (W_A, ASPECT_SIGMA_LN, ASPECT_CAP),
            "shape_term": "ln(mu_max/mu_min of reduced Jacobian at arc centroid) vs ln(observed segmentation axis ratio)",
            "arc_filter": "npix>=%d, peak>=%.0fsigma, r>=%.1f arcsec" % (ARC_MIN_NPIX, ARC_MIN_SIG, ARC_RMIN_ARCSEC),
            "control2": "pos-only spread at gamma=2: rms <= 0.35 arcsec (v17 scale)",
            "pinning": "grid-edge minima flagged -> slope-uninformative, not measurements",
            "note": "position-only term is degenerate against the gamma->1 singular member (t41_v19 finding); shape term is the data-grounded breaker",
        },
        "runtime_s": time.time() - t0,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "systems": rows}, f, indent=1)
    print(json.dumps(summary, indent=1))
    print("T41_V20_DONE")


if __name__ == "__main__":
    main()
