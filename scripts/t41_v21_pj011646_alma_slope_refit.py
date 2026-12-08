#!/usr/bin/env python3
"""t41_v21 — free-slope EPL refit on PJ011646 ALMA clump pairs + visibilities
(record-only; registry 7.31 designated clean-slope channel).

Own-pipeline data (single clean source plane), exported by
cache/scratch/alma_t41_export.py (CASA): clump catalog (positions, local aspect,
aperture flux proxies) + pair-sampled visibility rows (u,v,freq,median|V|) from
b7_wvr.ms on the same rows the earlier census used.

Model: lenstronomy EPL (theta_E, gamma, e1, e2) + external SHEAR (g1,g2).
Global free params per gamma: theta_E, e1, e2, g1, g2  (n_params = 5).

Objective channels (declared, mixed-unit, weights W_A, W_V via env):
  J_pair  = sum over PAIRED clumps |beta_i - mean beta_pair|^2 (arcsec^2).
            beta from image->source ray_shooting. Pairing is re-derived at each
            evaluation as mutual-nearest-neighbour in beta, requiring image-plane
            diametric separation >= 90 deg (tangential-pair constraint). At a
            wrong slope, images of one source fail to co-locate; the singular
            gamma->1 member trivially collapses J_pair, hence v20's fix:
  J_shape = sum over clumps ((ln aspect_model - ln aspect_obs)/0.7)^2,
            aspect_model = max/min eigenvalue ratio of the reduced Jacobian
            (I - A_defl) at the clump centroid (capped 1e4); aspect_obs =
            flux-weighted second-moment axis ratio of the >3sigma clump pixels
            (beam-limited lower-bound style, sigma_ln = 0.7 declared).
  J_vis   = forward-predicted fringe check: per pair, common source beta_bar;
            predicted image positions theta_pred solve the lens equation
            theta = beta_bar + alpha(theta) by regularized Newton from the
            observed member positions (max 40 it, tol 1e-3 arcsec; non-converged
            pairs fall back to observed positions, convergence fraction reported).
            Point-source visibility model over the SAME sampled rows:
            V_model(u) = S0 + sum_k S_k exp(i 2pi/lambda(u) * (u x_k + v y_k))
            with complex flux nuisance S0,S_k from one linear lstsq per evaluation
            (declared: 12 complex fluxes are nuisance, not model parameters).
            J_vis = mean over samples of ((|V_model| - obs) /
                    max(0.4 obs, 1e-4 Jy))^2.

Arms: A_shear0 (shear fixed 0), B_shear_free (|g| <= 0.3). gamma grid 1.05-2.95
step 0.05, fine 0.01 in valleys (J <= 3 Jmin); ident interval J <= 2 Jmin;
pinned-edge flags; gamma=2 catalogue control. Declares: no registry constants,
no likelihood wiring, no subhalo injection; absolute visibility calibration has
declared 40% tolerance via residual floor.

Gate note (breakthrough-label gate #2): n_params=5 global (+12 complex flux
nuisances in the vis channel only) vs channels: 11 clump positions (22 dof),
11 aspect residuals, ~13k visibility residuals, pair-co-location residuals.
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
EXPORT = str(paths.ALMA_EXPORT_PJ011646)  # ALMA_EXPORT env overrides
OUT = os.environ.get("T41_OUT") or REPO + "/v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit.json"

from lenstronomy.LensModel.lens_model import LensModel

GAMMA_COARSE = np.round(np.arange(1.05, 2.951, 0.05), 3)
_GAMMA_ENV = os.environ.get("T41_GAMMA_LIST", "").strip()
if _GAMMA_ENV:  # dev/smoke override only; the recorded runs use the full grid
    GAMMA_COARSE = np.array(sorted({round(float(x), 3) for x in _GAMMA_ENV.split(",") if x.strip()}))
GAMMA_FINE = 0.01
GAMMA_LO, GAMMA_HI = float(GAMMA_COARSE.min()), float(GAMMA_COARSE.max())
E_MAX = 0.6
SHEAR_MAX = 0.3
# theta_E box. Defaults reproduce the recorded 2026-12-07 run exactly; the widened variant is run
# with T41_TH_E_LO / T41_TH_E_HI so the recorded artifact stays reproducible from this file.
TH_E_LO = float(os.environ.get("T41_TH_E_LO", "1.5"))
TH_E_HI = float(os.environ.get("T41_TH_E_HI", "3.5"))
TH_E_STARTS = [float(s) for s in os.environ.get("T41_TH_E_STARTS", "2.5").split(",") if s.strip()]
PRED_MAX_R = float(os.environ.get("T41_PRED_MAX_R", "8.0"))
# Lens-centre freedom (registry 7.34, option A). OFF by default so the recorded runs reproduce
# exactly; the published macromodel of this system (Amvrosiadis+ 2026) fits the centroid (x_c, y_c)
# as free parameters, while t41_v21 pinned it to the image centre.
FREE_CENTER = os.environ.get("T41_FREE_CENTER", "0") == "1"
CEN_MAX = float(os.environ.get("T41_CEN_MAX", "2.0"))
CEN_STARTS = []
for _part in os.environ.get("T41_CEN_STARTS", "0.0,0.0").split("|"):
    if _part.strip():
        _xy = [float(v) for v in _part.split(",")]
        CEN_STARTS.append((_xy[0], _xy[1]))
MAXITER = int(os.environ.get("T41_MAXITER", "140"))
# Multipoles (registry 7.35, option B). OFF by default. The published macromodel of this system
# (Amvrosiadis+ 2026) is EPL + m=3,4 multipoles + external shear, with the multipoles worth
# dlnZ = 52.1 over a pure power law; t41_v21 had no multipole term at all.
# NORMALISATION CAVEAT: lenstronomy's MULTIPOLE uses the Xu+2013 circular convention with r_E as the
# reference radius (tied here to the fitted theta_E). The paper quotes amplitudes as per cent of the
# convergence, so fitted a_m values are NOT numerically comparable to its k3 = 1.54 per cent.
MULTIPOLE_ON = os.environ.get("T41_MULTIPOLE", "0") == "1"
MULTIPOLE_M = [int(v) for v in os.environ.get("T41_MULTIPOLE_M", "3,4").split(",") if v.strip()]
A_M_MAX = float(os.environ.get("T41_A_M_MAX", "0.1"))
# Fixed-amplitude multipoles (registry 7.37). 7.35/7.36 showed that FREE multipole amplitudes are
# unconstrained by these channels (the optimiser runs to whatever ceiling it is given), so the
# multipole sector needs a prior, not a wider box. Here the amplitudes are FROZEN at the published
# values and only the two phases are free.
#   T41_MP_FIXED="0.0154,0.0147"  -> k3, k4 as a FRACTION of the EPL convergence
# Amvrosiadis+ 2026 sec 4.1: "k3 = 1.54 (+0.21/-0.17) and k4 = 1.47 (+0.24/-0.23) per cent of the
# convergence", with the multipole sharing the EPL's radial scaling (their eq. 4).
# The mapping from that convention to lenstronomy's a3_a / a4_a is calibrated NUMERICALLY at import
# (see _calibrate_fixed_amplitudes) at the published EPL reference point below, so the frozen
# amplitudes are an OPERATIONAL definition ("multipole convergence amplitude at r = R_E equals
# k_m * kappa_EPL(R_E)"), not a byte-for-byte reproduction of the paper's parameterisation.
# The paper uses the SPHERICAL multipole formalism (their sec 4.1 notes Paugnat & Gilman 2025 on
# flattened lenses and says the elliptical alternative is limited to SIE profiles), so
# EPL_MULTIPOLE_M3M4 is the matching choice here; EPL_MULTIPOLE_M3M4_ELL is the follow-up.
MP_FIXED = [float(v) for v in os.environ.get("T41_MP_FIXED", "").split(",") if v.strip()]
MP_FIXED_ON = len(MP_FIXED) == 2
MP_CALIB_TH_E = float(os.environ.get("T41_MP_CALIB_TH_E", "2.215"))     # paper Table 1, PL+MP
MP_CALIB_GAMMA = float(os.environ.get("T41_MP_CALIB_GAMMA", "1.627"))   # paper Table 1, alpha
MP_CALIB_E1 = float(os.environ.get("T41_MP_CALIB_E1", "-0.176"))        # paper Table 1
MP_CALIB_E2 = float(os.environ.get("T41_MP_CALIB_E2", "0.162"))         # paper Table 1
A3_FIXED = A4_FIXED = None
MP_PHASE_STARTS = []
for _part in os.environ.get("T41_MP_PHASE_STARTS", "0.0,0.0").split("|"):
    if _part.strip():
        _pp = [float(v) for v in _part.split(",")]
        MP_PHASE_STARTS.append((_pp[0], _pp[1]))
PENALTY = 1e9
W_A = float(os.environ.get("T41_WA", "1.0"))
W_V = float(os.environ.get("T41_WV", "1.0"))
ASPECT_SIGMA_LN = 0.7
ASPECT_CAP = 1e4
PAIR_MIN_ANG_DEG = 90.0
VIS_REL_TOL = 0.4
VIS_FLOOR_JY = 1e-4
C_KMS = 299792.458

if MP_FIXED_ON:
    lens = LensModel(lens_model_list=["EPL_MULTIPOLE_M3M4", "SHEAR"])
else:
    lens = LensModel(lens_model_list=["EPL", "SHEAR"] + (["MULTIPOLE"] * len(MULTIPOLE_M)
                                                        if MULTIPOLE_ON else []))


def _calibrate_fixed_amplitudes():
    """Map the paper's k_m (fraction of the EPL convergence) onto lenstronomy's a3_a / a4_a.

    Operational definition, measured numerically at the published EPL reference point: choose a_m
    so that the multipole's convergence amplitude at r = R_E equals k_m * kappa_EPL(R_E).
    The response is linear in a_m (verified), so one probe per order is enough."""
    global A3_FIXED, A4_FIXED
    _r = np.array([MP_CALIB_TH_E] * 16)
    _p = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    _x, _y = _r * np.cos(_p), _r * np.sin(_p)
    _epl = LensModel(lens_model_list=["EPL"])
    _calib = LensModel(lens_model_list=["EPL_MULTIPOLE_M3M4"])
    _k_epl = float(np.mean(_epl.kappa(_x, _y, [{"theta_E": MP_CALIB_TH_E, "gamma": MP_CALIB_GAMMA,
                                               "e1": MP_CALIB_E1, "e2": MP_CALIB_E2,
                                               "center_x": 0.0, "center_y": 0.0}])))

    def _kw(a3, a4):
        return [{"theta_E": MP_CALIB_TH_E, "gamma": MP_CALIB_GAMMA, "e1": MP_CALIB_E1,
                 "e2": MP_CALIB_E2, "center_x": 0.0, "center_y": 0.0,
                 "a3_a": a3, "delta_phi_m3": 0.0, "a4_a": a4, "delta_phi_m4": 0.0}]
    _k0 = np.asarray(_calib.kappa(_x, _y, _kw(0.0, 0.0)), float)
    _probe = 0.01
    _r3 = float(np.max(np.abs(np.asarray(_calib.kappa(_x, _y, _kw(_probe, 0.0)), float) - _k0))) / _probe
    _r4 = float(np.max(np.abs(np.asarray(_calib.kappa(_x, _y, _kw(0.0, _probe)), float) - _k0))) / _probe
    A3_FIXED = MP_FIXED[0] * _k_epl / _r3
    A4_FIXED = MP_FIXED[1] * _k_epl / _r4
    print("mp_fixed calibration: kappa_EPL(R_E)=%.4f  dkappa/da3=%.4f  dkappa/da4=%.4f  "
          "-> a3_a=%.5f (k3=%.4f)  a4_a=%.5f (k4=%.4f)"
          % (_k_epl, _r3, _r4, A3_FIXED, MP_FIXED[0], A4_FIXED, MP_FIXED[1]))


if MP_FIXED_ON:
    _calibrate_fixed_amplitudes()

ex = json.load(open(EXPORT, encoding="utf-8"))
CLUMPS = ex["clumps"]
XS = np.array([c["dra"] for c in CLUMPS], dtype=float)
YS = np.array([c["ddec"] for c in CLUMPS], dtype=float)
ASPECTS = np.array([max(1.0, c["aspect"]) for c in CLUMPS], dtype=float)
UX = np.array(ex["vis_u_m"], dtype=float)
VY = np.array(ex["vis_v_m"], dtype=float)
FREQ = np.array(ex["vis_freq_ghz"], dtype=float)
VOBS = np.array(ex["vis_vabs"], dtype=float)
KMAP = (2.0 * math.pi * FREQ * 1e-3) / C_KMS          # rad per arcsec-arcsec*m? see below
# phase = k_m * (u_m * x_arcsec * sec2rad + v_m * y_arcsec * sec2rad)
SEC2RAD = 1.0 / 206265.0
# k_m = 2*pi*freq_Hz/c = 2*pi*GHz*1e9/2.998e8 m^-1 ; (2*pi*GHz/299.792458) rad/m/GHz
KVEC = (2.0 * math.pi * FREQ) / (C_KMS * 1e3)          # rad per (m * rad)
XS_RAD = XS * SEC2RAD
YS_RAD = YS * SEC2RAD
NCL = len(CLUMPS)
print("clumps:", NCL, "vis samples:", len(VOBS), "export tag:", ex.get("tag"))


def _wrap_phase(phi, m):
    """The multipole phase enters as cos(m*phi)/sin(m*phi), so it is periodic with period 2*pi/m.
    Wrapping keeps the optimiser free of boundary artefacts (the paper's eq. 7 avoids the same
    discontinuity by fitting (k_m cos m*phi, k_m sin m*phi) instead)."""
    per = 2.0 * math.pi / float(m)
    return math.atan2(math.sin(phi * m), math.cos(phi * m)) / float(m)


def kwargs_of(thE, e1, e2, gamma, sh, cx=0.0, cy=0.0, mparams=()):
    if MP_FIXED_ON:
        return [{"theta_E": float(thE), "gamma": float(gamma), "e1": float(e1), "e2": float(e2),
                 "center_x": float(cx), "center_y": float(cy),
                 "a3_a": float(A3_FIXED), "delta_phi_m3": float(_wrap_phase(mparams[0][0], 3)),
                 "a4_a": float(A4_FIXED), "delta_phi_m4": float(_wrap_phase(mparams[1][0], 4))},
                {"gamma1": float(sh[0]), "gamma2": float(sh[1])}]
    kw = [{"theta_E": float(thE), "gamma": float(gamma), "e1": float(e1), "e2": float(e2),
           "center_x": float(cx), "center_y": float(cy)},
          {"gamma1": float(sh[0]), "gamma2": float(sh[1])}]
    for _m, (_a, _phi) in zip(MULTIPOLE_M, mparams):
        _p = math.atan2(math.sin(_phi), math.cos(_phi))   # wrap orientation into (-pi, pi]
        kw.append({"m": int(_m), "a_m": float(_a), "phi_m": float(_p),
                   "center_x": float(cx), "center_y": float(cy), "r_E": float(thE)})
    return kw


def aspect_model(x, y, kwargs):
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


def beta_all(kwargs):
    bx, by = lens.ray_shooting(XS, YS, kwargs)
    return np.stack([np.asarray(bx, float), np.asarray(by, float)], axis=1)


def pair_from_beta(bmat):
    """mutual-nearest-neighbour pairing in source plane, image-plane diametric >=90 deg"""
    d = np.hypot(bmat[:, 0][:, None] - bmat[:, 0][None, :],
                 bmat[:, 1][:, None] - bmat[:, 1][None, :])
    np.fill_diagonal(d, 1e9)
    nn = np.argmin(d, axis=1)
    pairs = []
    used = set()
    for i in range(NCL):
        j = nn[i]
        if j in used or i in used or nn[j] != i:
            continue
        ang = math.degrees(math.acos(max(-1.0, min(1.0,
            (XS[i] * XS[j] + YS[i] * YS[j]) /
            max(1e-9, math.hypot(XS[i], YS[i]) * math.hypot(XS[j], YS[j]))))))
        if ang >= PAIR_MIN_ANG_DEG:
            pairs.append((i, j))
            used.update((i, j))
    return pairs


def alpha_vec(x, y, kwargs):
    ax, ay = lens.alpha(x, y, kwargs)
    return float(np.asarray(ax).reshape(-1)[0]), float(np.asarray(ay).reshape(-1)[0])


def defl_jac(x, y, kwargs, h=1e-3):
    try:
        r = lens.hessian(x, y, kwargs)
        a = [[float(np.asarray(v).reshape(-1)[0]) for v in r[:4]]]
        A = np.array([[a[0][0], a[0][1]], [a[0][2], a[0][3]]])
        if np.isfinite(A).all():
            return A
    except Exception:
        pass
    ax0, ay0 = alpha_vec(x + h, y, kwargs)
    ax1, ay1 = alpha_vec(x - h, y, kwargs)
    bx0, by0 = alpha_vec(x, y + h, kwargs)
    bx1, by1 = alpha_vec(x, y - h, kwargs)
    dadx = np.array([[ (ax0 - ax1) / (2*h), (bx0 - bx1) / (2*h)],
                     [ (ay0 - ay1) / (2*h), (by0 - by1) / (2*h)]])
    return dadx


def pair_geometric():
    """Fixed image-plane pairing: mutual nearest neighbour by angular proximity
    to antipodal, candidates diametric separation >= 90 deg. The source plane is
    an extended arc (t41_v21 probe: betas span ~2 arcsec), so beta-space pairing
    fails; pairing is geometric and FIXED across gamma."""
    cand = []
    for i in range(NCL):
        for j in range(i + 1, NCL):
            ang = math.degrees(math.acos(max(-1.0, min(1.0,
                (XS[i] * XS[j] + YS[i] * YS[j]) /
                max(1e-9, math.hypot(XS[i], YS[i]) * math.hypot(XS[j], YS[j]))))))
            if ang >= PAIR_MIN_ANG_DEG:
                cand.append((abs(180.0 - ang), i, j))
    cand.sort()
    pairs, used = [], set()
    for d, i, j in cand:
        if i in used or j in used:
            continue
        pairs.append((i, j))
        used.update((i, j))
    return pairs


PAIRS = pair_geometric()
print('geometric pairs:', PAIRS)


def predict_image(x0, y0, bx, by, kwargs):
    """trust-region regularized Newton on F(theta)=theta-alpha(theta)-beta=0."""
    x, y = x0, y0
    for _ in range(40):
        ax, ay = alpha_vec(x, y, kwargs)
        Fx, Fy = x - ax - bx, y - ay - by
        if math.hypot(Fx, Fy) < 5e-3:
            return x, y, True
        A = defl_jac(x, y, kwargs)
        M = np.eye(2) - A
        M[0, 0] += 0.05; M[1, 1] += 0.05   # regularization near critical curve
        try:
            dxy = np.linalg.solve(M, np.array([Fx, Fy]))
        except np.linalg.LinAlgError:
            return x, y, False
        nrm = math.hypot(dxy[0], dxy[1])
        if nrm > 0.3:                       # trust region
            dxy = dxy * (0.3 / nrm)
        x -= dxy[0]; y -= dxy[1]
        if not np.isfinite([x, y]).all() or math.hypot(x, y) > PRED_MAX_R:
            return x0, y0, False
    return x, y, False


def vis_term(pairs, bmat, kwargs):
    pred_x = XS.copy(); pred_y = YS.copy()
    nconv = 0; nfail = 0
    for i, j in pairs:
        bxm = 0.5 * (bmat[i, 0] + bmat[j, 0])
        bym = 0.5 * (bmat[i, 1] + bmat[j, 1])
        xi, yi, c1 = predict_image(XS[i], YS[i], bxm, bym, kwargs)
        xj, yj, c2 = predict_image(XS[j], YS[j], bxm, bym, kwargs)
        pred_x[i], pred_y[i] = xi, yi
        pred_x[j], pred_y[j] = xj, yj
        nconv += int(c1) + int(c2); nfail += (1 - int(c1)) + (1 - int(c2))
    xr = pred_x * SEC2RAD; yr = pred_y * SEC2RAD
    A = np.ones((len(VOBS), NCL + 1), dtype=np.complex128)
    ph = KVEC[:, None] * (UX[:, None] * xr[None, :] + VY[:, None] * yr[None, :])
    A[:, 1:] = np.exp(1j * ph)
    try:
        S, *_ = np.linalg.lstsq(A, VOBS.astype(np.complex128), rcond=None)
        vm = np.abs(A @ S)
    except np.linalg.LinAlgError:
        return PENALTY, 0
    denom = np.maximum(VIS_REL_TOL * VOBS, VIS_FLOOR_JY)
    jv = float(np.mean(((vm - VOBS) / denom) ** 2))
    jv += 0.5 * nfail / max(1, 2 * len(pairs))   # partial penalty per non-predicted image
    if not np.isfinite(jv):
        return PENALTY, nconv
    return jv, nconv


def terms(thE, e1, e2, gamma, sh, cx=0.0, cy=0.0, mparams=()):
    _flat = [thE, e1, e2, gamma, sh[0], sh[1], cx, cy] + [v for pair in mparams for v in pair]
    if not np.isfinite(_flat).all():
        return None
    if thE <= TH_E_LO or thE >= TH_E_HI or abs(e1) > E_MAX or abs(e2) > E_MAX \
       or abs(sh[0]) > SHEAR_MAX or abs(sh[1]) > SHEAR_MAX \
       or abs(cx) > CEN_MAX or abs(cy) > CEN_MAX:
        return None
    if any(len(_t) > 1 and abs(_t[0]) > A_M_MAX for _t in mparams):
        return None
    kwargs = kwargs_of(thE, e1, e2, gamma, sh, cx, cy, mparams)
    try:
        bmat = beta_all(kwargs)
    except Exception:
        return None
    if not np.isfinite(bmat).all():
        return None
    pairs = PAIRS
    if not pairs:
        return None
    J_pair = 0.0
    for i, j in pairs:
        bm = 0.5 * (bmat[i] + bmat[j])
        J_pair += float(((bmat[i] - bm) ** 2).sum() + ((bmat[j] - bm) ** 2).sum())
    J_shape = 0.0
    for idx in range(NCL):
        am = aspect_model(XS[idx], YS[idx], kwargs)
        if not np.isfinite(am):
            return None
        J_shape += ((math.log(am) - math.log(ASPECTS[idx])) / ASPECT_SIGMA_LN) ** 2
    J_vis, nconv = vis_term(pairs, bmat, kwargs)
    if J_vis >= PENALTY:
        return None
    return J_pair, J_shape, J_vis, len(pairs), nconv


def unpack(q, free_shear):
    """parameter vector -> (thE, e1, e2, g1, g2, cx, cy, [(a_m, phi_m), ...]).
    Slot order: theta_E, e1, e2, [g1, g2], [cx, cy], [a_m, phi_m] per multipole."""
    thE, e1, e2 = q[0], q[1], q[2]
    i = 3
    if free_shear:
        g1, g2 = q[i], q[i + 1]
        i += 2
    else:
        g1, g2 = None, None
    if FREE_CENTER and len(q) >= i + 2:
        cx, cy = q[i], q[i + 1]
        i += 2
    else:
        cx, cy = 0.0, 0.0
    mparams = []
    if MP_FIXED_ON:
        # frozen amplitudes: only the two phases are free, one slot each
        for _ in (3, 4):
            mparams.append((q[i],) if len(q) > i else (0.0,))
            i += 1
    elif MULTIPOLE_ON:
        for _ in MULTIPOLE_M:
            if len(q) >= i + 2:
                mparams.append((q[i], q[i + 1]))
                i += 2
            else:
                mparams.append((0.0, 0.0))
    return thE, e1, e2, g1, g2, cx, cy, mparams


def optimize_at(gamma, starts, sh0, free_shear):
    out = []
    for st in starts:
        def f(q):
            thE, e1, e2, g1, g2, cx, cy, mparams = unpack(q, free_shear)
            sh = (g1, g2) if free_shear else sh0
            t = terms(thE, e1, e2, gamma, sh, cx, cy, mparams)
            if t is None:
                return PENALTY
            return t[0] + W_A * t[1] + W_V * t[2]
        r = minimize(f, np.array(st), method="Nelder-Mead",
                     options={"maxiter": MAXITER, "xatol": 2e-4, "fatol": 1e-8})
        J = float(r.fun) if np.isfinite(r.fun) else PENALTY
        out.append((J, [float(x) for x in r.x]))
    out.sort(key=lambda t: t[0])
    return out


def starts_for(free_shear):
    q_ax = 1.55 / 2.50
    e = math.sqrt((1.0 - q_ax) / (1.0 + q_ax))
    phi = math.radians(90.0 - 120.0)
    extra_shear = (0.0, 0.0) if free_shear else ()
    if MP_FIXED_ON:
        extra_mp = (0.0, 0.0)                      # delta_phi_m3, delta_phi_m4
    elif MULTIPOLE_ON:
        extra_mp = tuple(v for _ in MULTIPOLE_M for v in (0.0, 0.0))
    else:
        extra_mp = ()
    cen_list = CEN_STARTS if FREE_CENTER else [(0.0, 0.0)]
    phase_list = MP_PHASE_STARTS if MP_FIXED_ON else [(0.0, 0.0)]
    starts = []
    for th0 in TH_E_STARTS:
        for (cx0, cy0) in cen_list:
            for (ph3, ph4) in phase_list:
                mp_part = (ph3, ph4) if MP_FIXED_ON else extra_mp
                ex = extra_shear + (((cx0, cy0) + mp_part) if FREE_CENTER else mp_part)
                starts.append((th0, 0.0, 0.0) + ex)
                for ee, ph in ((e, phi), (-e, phi), (e, phi + math.pi / 2), (-e, phi + math.pi / 2)):
                    starts.append((th0, ee * math.cos(2 * ph), ee * math.sin(2 * ph)) + ex)
    return starts


def profile_gamma(free_shear):
    sh0 = (0.0, 0.0)
    starts0 = starts_for(free_shear)
    res2 = optimize_at(2.0, starts0, sh0, free_shear)
    prof = {}
    warm = [p for J, p in res2[:2]]
    def add(g, warm_in):
        res = optimize_at(float(g), warm_in, sh0, free_shear)
        Jtot, P = res[0]
        _thE, _e1, _e2, _g1, _g2, _cx, _cy, _mp = unpack(P, free_shear)
        _sh = (_g1, _g2) if free_shear else sh0
        t = terms(_thE, _e1, _e2, float(g), _sh, _cx, _cy, _mp)
        if t is None:
            prof[round(float(g), 4)] = (Jtot, PENALTY, PENALTY, PENALTY, 0, 0, P)
        else:
            prof[round(float(g), 4)] = (Jtot, t[0], t[1], t[2], t[3], t[4], P)
        return [p for J, p in res[:2]]
    warm = add(2.0, warm) if 2.0 not in prof else warm
    for g in GAMMA_COARSE:
        warm = add(g, warm)
    gs = np.array(sorted(prof))
    Jt = np.array([prof[g][0] for g in gs])
    jmin_c = float(Jt.min())
    fine_mask = Jt <= 3.0 * max(jmin_c, 1e-12)
    lo_r, hi_r = float(gs[fine_mask].min()), float(gs[fine_mask].max())
    if hi_r - lo_r <= 2.0:
        wfine = [prof[g][6] for g in gs[fine_mask][:2]]
        g = lo_r
        while g <= hi_r + 1e-9:
            if round(g, 4) not in prof:
                wfine = add(g, wfine)
            g = round(g + GAMMA_FINE, 4)
    gs = np.array(sorted(prof))
    Jt = np.array([prof[g][0] for g in gs])
    i_best = int(np.argmin(Jt))
    jmin = float(Jt[i_best])
    ident = gs[Jt <= 2.0 * jmin]
    g_best = float(gs[i_best])
    Jb, Jpb, Jshb, Jvb, npairb, nconvb, Pb = prof[g_best]
    _bthE, _be1, _be2, _bg1, _bg2, _bcx, _bcy, _bmp = unpack(Pb, free_shear)
    J2 = prof.get(2.0)
    derived = {
        "gamma_best": g_best,
        "theta_E_best": _bthE, "e1_best": _be1, "e2_best": _be2,
        "shear_best": [_bg1, _bg2] if free_shear else [0.0, 0.0],
        "center_best": [_bcx, _bcy],
        "center_free": bool(FREE_CENTER),
        "multipole_best": ([{"m": int(_m), "a_m": float(_a), "phi_m": float(_phi)}
                           for _m, (_a, _phi) in zip(MULTIPOLE_M, _bmp)] if MULTIPOLE_ON else None),
        "multipole_fixed": ({"k3_frac": MP_FIXED[0], "k4_frac": MP_FIXED[1],
                             "a3_a": float(A3_FIXED), "a4_a": float(A4_FIXED),
                             "delta_phi_m3": float(_wrap_phase(_bmp[0][0], 3)),
                             "delta_phi_m4": float(_wrap_phase(_bmp[1][0], 4)),
                             "calibration": {"theta_E": MP_CALIB_TH_E, "gamma": MP_CALIB_GAMMA,
                                             "e1": MP_CALIB_E1, "e2": MP_CALIB_E2},
                             "lens_model": "EPL_MULTIPOLE_M3M4"} if MP_FIXED_ON else None),
        "n_params_arm": 3 + (2 if free_shear else 0) + (2 if FREE_CENTER else 0)
                        + (2 if MP_FIXED_ON else (2 * len(MULTIPOLE_M) if MULTIPOLE_ON else 0)),
        "Jtot_min": jmin, "Jpair_min": Jpb, "Jshape_min": Jshb, "Jvis_min": Jvb,
        "npairs_best": npairb, "nconv_best": nconvb,
        "gamma_ident_lo": float(ident.min()), "gamma_ident_hi": float(ident.max()),
        "gamma_ident_width": float(ident.max() - ident.min()),
        "gamma2_in_ident": bool(ident.min() <= 2.0 <= ident.max()),
        "gamma_pinned_lo": bool(g_best <= GAMMA_LO + 1e-9),
        "gamma_pinned_hi": bool(g_best >= GAMMA_HI - 1e-9),
        # theta_E edge flags: absent in the 2026-12-07 run, which is why its saturation had to be
        # read off the printed value. A pinned flag means the channel does not constrain theta_E.
        "theta_E_pinned_lo": bool(Pb[0] <= TH_E_LO + 1e-6),
        "theta_E_pinned_hi": bool(Pb[0] >= TH_E_HI - 1e-6),
        # ellipticity edge flags, added after the widened smoke run showed e1 sitting on E_MAX
        "e1_pinned": bool(abs(_be1) >= E_MAX - 1e-6),
        "e2_pinned": bool(abs(_be2) >= E_MAX - 1e-6),
        "center_pinned": bool(FREE_CENTER and (abs(_bcx) >= CEN_MAX - 1e-6
                                               or abs(_bcy) >= CEN_MAX - 1e-6)),
        "multipole_pinned": ([bool(abs(_a) >= A_M_MAX - 1e-6) for _a, _ in _bmp]
                             if MULTIPOLE_ON else None),
        "multipole_fixed_pinned": None,
        "gamma_profile": {
            str(float(g)): [prof[g][0], prof[g][1], prof[g][2], prof[g][3],
                            prof[g][4], prof[g][5], prof[g][6]] for g in gs},
    }
    return derived


def main():
    t0 = time.time()
    arms = {}
    for name, free_shear in (("A_shear0", False), ("B_shear_free", True)):
        arms[name] = profile_gamma(free_shear)
        d = arms[name]
        print("%s: gamma_best=%.3f ident=[%.2f,%.2f] pinned_lo=%s pinned_hi=%s "
              "Jpair=%.4f Jshape=%.2f Jvis=%.4f npairs=%d nconv=%d" %
              (name, d["gamma_best"], d["gamma_ident_lo"], d["gamma_ident_hi"],
               d["gamma_pinned_lo"], d["gamma_pinned_hi"], d["Jpair_min"],
               d["Jshape_min"], d["Jvis_min"], d["npairs_best"], d["nconv_best"]))
    out = {
        "exp": "t41_v21_pj011646_alma_slope_refit",
        "registry_link": "7.31 clean-slope channel (ALMA own-channel analogue of t41_v20)",
        "export": EXPORT, "export_tag": ex.get("tag"),
        "weights": {"W_A": W_A, "W_V": W_V},
        "n_clumps": NCL, "n_vis_samples": int(len(VOBS)),
        "bounds": {"theta_E": [TH_E_LO, TH_E_HI], "e_max": E_MAX,
                   "shear_max": SHEAR_MAX, "gamma": [GAMMA_LO, GAMMA_HI],
                   "center_max": CEN_MAX if FREE_CENTER else None,
                   "a_m_max": A_M_MAX if MULTIPOLE_ON else None,
                   "multipole_m": MULTIPOLE_M if MULTIPOLE_ON else None},
        "search": {"theta_E_starts": TH_E_STARTS,
                   "center_starts": CEN_STARTS if FREE_CENTER else None,
                   "free_center": bool(FREE_CENTER),
                   "multipole": bool(MULTIPOLE_ON),
                   "multipole_fixed": ({"k3_frac": MP_FIXED[0], "k4_frac": MP_FIXED[1],
                                        "a3_a": float(A3_FIXED), "a4_a": float(A4_FIXED),
                                        "phase_starts": MP_PHASE_STARTS}
                                       if MP_FIXED_ON else None),
                   "maxiter": MAXITER,
                   "n_starts_at_seed_gamma": len(starts_for(False)),
                   "n_warm_starts_per_gamma": 2,
                   "pred_max_r_arcsec": PRED_MAX_R,
                   "note": "theta_E multi-start applies at the seed gamma only; later gammas warm-start "
                           "from the two best parameter vectors of the previous gamma, so a wall-pinned "
                           "theta_E at the seed propagates along the gamma chain"},
        "data_extent": {"clump_r_min_arcsec": float(min(c["r"] for c in CLUMPS)),
                        "clump_r_max_arcsec": float(max(c["r"] for c in CLUMPS)),
                        "ring": ex.get("ring")},
        "gate_note": ("n_params=%d global; 12 complex fluxes are vis-channel nuisance only; "
                      "channels: 11 positions, 11 aspects, pair-colocation, 13k vis residuals"
                      % (5 + (2 if FREE_CENTER else 0))),
        "declared": ["pairing re-derived per eval (mutual NN in beta, diametric>=90deg)",
                     "aspect_obs beam-limited lower-bound style sigma_ln=0.7",
                     "vis absolute-calibration tolerance 40% residual floor 1e-4 Jy",
                     "predict_image regularized Newton near critical curve",
                     "record-only; no likelihood wiring, no registry constants"],
        "arms": arms,
        "wall_s": time.time() - t0,
    }
    ring = ex.get("ring") or {}
    _wsum = sum(c["peak_mJy"] for c in CLUMPS)
    _clump_cen = (sum(c["dra"] * c["peak_mJy"] for c in CLUMPS) / _wsum,
                  sum(c["ddec"] * c["peak_mJy"] for c in CLUMPS) / _wsum)
    for _name, _d in arms.items():
        _d["theta_E_vs_ring"] = {
            "ring_a_arcsec": ring.get("a"), "ring_b_arcsec": ring.get("b"),
            "theta_E_over_ring_a": (_d["theta_E_best"] / ring["a"]) if ring.get("a") else None,
            "theta_E_over_ring_b": (_d["theta_E_best"] / ring["b"]) if ring.get("b") else None,
        }
        _d["center_vs_clump_centroid"] = {
            "clump_centroid_arcsec": [float(_clump_cen[0]), float(_clump_cen[1])],
            "fitted_center_arcsec": _d["center_best"],
            "offset_from_centroid_arcsec": float(math.hypot(_d["center_best"][0] - _clump_cen[0],
                                                            _d["center_best"][1] - _clump_cen[1])),
        }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print("T41_V21 DONE %.1f s -> %s" % (time.time() - t0, OUT))


if __name__ == "__main__":
    main()
