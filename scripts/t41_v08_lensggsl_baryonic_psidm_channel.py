# -*- coding: utf-8 -*-
"""t41_v08_lensggsl_baryonic_psidm_channel.py

DRAFT lensing channel (candidate Channel 25): cluster galaxy-galaxy strong-lensing
(GGSL) cross-section ratio R_GGSL = sigma_GGSL_SIDM / sigma_GGSL_CDM, mapped from
our canonical sigma_eff(v) through the published BaryonicPSIDM machinery
(arXiv:2611.27249, Yang+ 2026; upstream code commit 34bd48e7, GPL-3.0, vendored
in third_party/BaryonicPSIDM).

STANDALONE DRAFT - NOT wired into the T88.CE posterior, channels.json, or any
paper claim. Physics-change gate applies before adoption.

Pipeline (equations transcribed from the arXiv HTML5 LaTeX, not the PDF text layer):
  1. sigma_eff averaging: their Eq (1) Rutherford dsigma/dcostheta, Eq (3) v^5 sin^2
     transport average, Eq (4) Maxwellian relative-speed f(v) with
     nu_eff = 0.64 Vmax [1 + rhoH rH^2 / (2 rho_s rs^2)]^(1/2).
     VALIDATION A: reproduce published Table 1 sigma_eff (sigma0/m=10.7, w=505).
  2. tau scaling: their Eq (17) t_cb = (150/C)/(s rho_eff v_b), s = sigma_eff/m,
     C=0.9, alpha=1.6, gamma=20 => tau = t/t_cb, so tau_ours = tau_pub * s_ours/s_theirs
     at fixed halo configuration and elapsed time. tau_eval = min(tau, 1.1) (paper
     Sec C.3 cap).
     VALIDATION B: back out per-subhalo elapsed time t_i = tau_pub * t_cb and check it
     is formation-time-plausible.
  3. Profiles: rhoDZcore_cal(Mh, Ms, r, rhosx, c200, rsx, tau, rhoH, rH, rhoss, rss)
     on the published TNG300-1 main0 subhalo sample (198 rows; row i=0 is the host
     and is excluded). CDM baseline = tau=0 (initial contracted DZ profile).
  4. Lens proxy: their Eqs (38)-(41): Sigma(R), M2D(<R>), Sigma_cr, reduced deflection;
     isolated-lens tangential critical curve alpha(theta)=theta, i.e.
     M2D(<R_E) = pi Sigma_cr R_E^2 (host convergence/shear omitted - declared limit).
     sigma_T proxy = theta_E,eff^2 (calibrated against their own Table 1:
     sigma_T/theta_E^2 ratios 1.01-1.13 across benchmarks).
     Selection 0.5" < theta_E <= 3" and aggregation per their Eq (43).
     VALIDATION C: with tau_pub as-is, the proxy must land near the published
     Halo-1 (w=120, sigma0/m=70) ratio 1.45 and model-A (w=500, sigma0/m=20) ratio 1.51.
  5. Our model: sigma_eff(v) = f_H^2 [sigma_0 (v_ref/v)^a + sigma_peak
     exp(-(v - v_target)^2 / (2 sigma_1^2))] (repo canonical pair; amplitudes from
     scripts/constants.py). Effective s per subhalo = v^5-f(v) average of that curve
     (same averaging machinery as the reference models; our sigma(v) is already the
     transport cross section, so no extra angular factor - declared convention).
  6. Scenarios: canonical live pair; T88.CE v0.8 posterior background amplitudes
     (MAP / 16 / median / 84 of sigma_m_0_derived, legacy amplitudes converted via
     PAIRING_K; peak held at canonical value); no-peak nuisance variant; and a
     background-boost scan to find the k* reproducing R_GGSL >= 1.43.
  7. Uncertainty: subhalo bootstrap (1000 resamples, seed recorded).

Seed discipline (Standing Practice 32): RNG seed 20261126; every scenario reports
16/84 bootstrap intervals; no unseeded randomness anywhere in the script.
"""

import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "third_party" / "BaryonicPSIDM"))

from constants import (  # noqa: E402
    SIGMA_0_CM2_PER_G, A_SLOPE, V_REF_KMS, SIGMA_PEAK_CM2_PER_G,
    V_TARGET_KMS, SIGMA_KMS, F_H_CANONICAL,
    SIGMA_PEAK_CM2_PER_G_NUISANCE, PAIRING_K_LEGACY_TO_CANONICAL,
)
from lib.parametricCoredDZ import (  # noqa: E402
    rhoDZcore_cal, BENCHMARK_REFERENCE_PARAMETERS, clear_model_caches,
)
from lib.vd_sigma import derivative  # noqa: E402  (scipy-legacy shim in vendored copy)

SEED = 20261126
UPSTREAM_COMMIT = "34bd48e72de759dd78bebdc485a474a3b204ba0a"
OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v08_lensggsl_channel_draft.json"
CSV = REPO / "data" / "reference" / "baryonic_psidm" / "PM_data_main0_w_120_sigma0_70.csv"

# ---------------------------------------------------------------------------
# Physical constants (CGS unless noted)
# ---------------------------------------------------------------------------
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
MSUN = 1.98847e33
KPC_CM = 3.085677581e21
MSUNKPC3_TO_GCM3 = MSUN / KPC_CM**3
S_PER_GYR = 3.15576e16
ARCSEC_RAD = math.pi / 180.0 / 3600.0

# Baryon-collapse timescale, their exact unit system (legacy tcb, verified against
# hardcoded example values; tau = t / t_cb so tau ~ sigma_eff, C=0.9, alpha=1.6, gamma=20)
GG_REF = 4.30073e-6          # kpc^3 / (Msun Gyr^2), their GG
SIGMA_CONV_REF = 2.09e-10    # cm^2/g -> their internal units, their constant
CB_ALPHA = 1.6
CB_GAMMA = 20.0
CB_C = 0.9
TAU_CAP = 1.1

# Hardcoded t_cb values from upstream example/plot_simulation_vs_parametric.py (validation B0)
TCB_EXAMPLE = {
    "BM11_DMO": (6.890540000000000e6, 9.10468, 0.0, 1.0, 10.0, 65.86912110925157),
    "BM11_B":   (6.890540000000000e6, 9.10468, 3.563527995543644e8, 0.767986389328751, 10.0, 25.343761928125183),
    "BM11_R2":  (6.890540000000000e6, 9.10468, 8.951177620310610e7, 1.2171764003499277, 10.0, 32.20788474621624),
    "BM11_M2":  (6.890540000000000e6, 9.10468, 1.4182844e7, 1.980263, 10.0, 11.89224054624407),
    "BM12_MW":  (1.2260408e7, 15.5453, 3.0618644436627945e7, 0.9409621853935917, 5.0, 8.954686877236082),
}

# Published benchmarks (paper Sec IV; example constants incl. Mh, Ms, snapshot cadence) - validation D
BENCHMARK_CASES = {
    "BM10_c": dict(rhos=3.7e7, rs=3.8, c200=27.06, rhoH=2.37e8, rH=1.405,
                   Mh=6.1e10, Ms=4.1e9, s=8.0, dt=0.20, nsnap=10),
    "BM11_c": dict(rhos=5.3890848e6, rs=7.0, c200=17.47, rhoH=1.61672544e8, rH=3.118934,
                   Mh=1.0e11, Ms=1.4e9, s=9.0, dt=0.05, nsnap=200),
    "BM12_c": dict(rhos=8914384.2927, rs=17.5, c200=15.67, rhoH=5.0849073e7, rH=1.371643,
                   Mh=1.3e12, Ms=3.7e10, s=4.5, dt=0.15, nsnap=20),
    "BM11":   dict(rhos=6790343.0, rs=15.58, c200=219.8 / 15.58, rhoH=0.347e10, rH=0.651,
                   Mh=5.7e11, Ms=6.0e9, s=6.5, dt=0.25, nsnap=30),
    "BM12":   dict(rhos=3.6e6, rs=24.0, c200=10.9, rhoH=7.668e8, rH=1.9176,
                   Mh=1.0e12, Ms=3.4e10, s=5.0, dt=0.05, nsnap=130),
    "BM13":   dict(rhos=4.3e6, rs=50.4, c200=6.9, rhoH=1.01136e9, rH=3.528,
                   Mh=1.3e13, Ms=2.5e11, s=1.65, dt=0.25, nsnap=52),
}

# Published reference models (paper Sec V)
MODEL_B = (70.0, 120.0)   # sigma0/m cm^2/g, w km/s   (CSV tau model; Halo-1 published ratio 1.45)
MODEL_A = (20.0, 500.0)   # Halo-1 published ratio 1.51
PUBLISHED_HALO1_RATIOS = {"B_w120_sigma70": 1.45, "A_w500_sigma20": 1.51}

# Table 1 published sigma_eff/m (cm^2/g) at sigma0/m=10.7, w=505 for the six benchmarks
TABLE1_SIGMA_EFF = {
    "BM13": 1.65,   # BM13.1-c
    "BM12": 5.0,    # BM12.0
    "BM12_c": 4.5,  # BM12.1-c
    "BM11": 6.5,    # BM11.8
    "BM11_c": 9.0,  # BM11.0-c
    "BM10_c": 8.0,  # BM10.8-c
}

# ---------------------------------------------------------------------------
# Lensing geometry (astropy; declared cosmology)
# ---------------------------------------------------------------------------
from astropy.cosmology import Planck18  # noqa: E402
from astropy import units as u  # noqa: E402

Z_L, Z_S = 0.439, 3.0
_cosmo = Planck18
D_L_KPC = float(_cosmo.angular_diameter_distance(Z_L).to(u.kpc).value)
D_S_KPC = float(_cosmo.angular_diameter_distance(Z_S).to(u.kpc).value)
D_LS_KPC = float(_cosmo.angular_diameter_distance_z1z2(Z_L, Z_S).to(u.kpc).value)
# Eq (40): Sigma_cr = c^2/(4 pi G) * Ds/(Dl Dls); computed CGS, converted Msun/kpc^2
SIGMA_CR = (C_CGS**2 / (4.0 * math.pi * G_CGS)) * (
    (D_S_KPC * KPC_CM) / ((D_L_KPC * KPC_CM) * (D_LS_KPC * KPC_CM))
) * (KPC_CM**2 / MSUN)
THETA_MAX_KPC = 3.05 * ARCSEC_RAD * D_L_KPC  # 3" cap with margin


# ---------------------------------------------------------------------------
# sigma_eff averaging machinery
# ---------------------------------------------------------------------------
_GL_U, _GL_W = np.polynomial.legendre.leggauss(80)
# leggauss nodes live on [-1,1]; the transport integral lives on [0,1] -> map them
_GL_U01 = 0.5 * (_GL_U + 1.0)
_GL_W01 = 0.5 * _GL_W

_X_GRID = np.logspace(-2.0, 1.75, 900)  # x = v/w


def _J_x(x):
    """J(x) = int_0^1 u(1-u)/(1 + x^2 u)^2 du  (angular transport integral, Eq 1/3)."""
    x2 = np.asarray(x, dtype=float) ** 2
    U = _GL_U01[None, :]
    W = _GL_W01[None, :]
    return np.sum(W * U * (1.0 - U) / (1.0 + np.maximum(x2[:, None] * U, -0.9)) ** 2, axis=1)


_J_INTERP = np.interp(np.log(_X_GRID), np.log(_X_GRID), _J_x(_X_GRID), left=_J_x(np.array([0.0]))[0])


def _interp_J(x):
    lx = np.log(np.clip(x, 1e-6, None))
    return np.interp(lx, np.log(_X_GRID), _J_INTERP)


def _v_grid(nu):
    """Linear relative-speed grid 0..10 nu (Eq 4 Maxwellian support)."""
    return np.linspace(0.0, 10.0 * nu, 360)


def _w_v5(nu):
    v = _v_grid(nu)
    f = v**2 * np.exp(-(v**2) / (4.0 * nu**2)) / (2.0 * math.sqrt(math.pi) * nu**3)
    return v, v**5 * f


def sigma_eff_rutherford(sigma0, w, nu_kms):
    """Their Eqs (1)+(3)+(4): effective transport cross section, cm^2/g."""
    v, w5 = _w_v5(nu_kms)
    J = _interp_J(v / w)
    return float(6.0 * sigma0 * np.trapezoid(w5 * J, v) / np.trapezoid(w5, v))


def sigma_eff_from_curve(sigma_fn, nu_kms):
    """Average an already angle-integrated sigma(v) [cm^2/g] with the v^5 f(v) weight."""
    v, w5 = _w_v5(nu_kms)
    sig = sigma_fn(np.maximum(v, 1e-3))
    return float(np.trapezoid(w5 * sig, v) / np.trapezoid(w5, v))


# ---------------------------------------------------------------------------
# Our canonical sigma_eff(v) (repo pair; identical to canonical_numbers.sigma_eff_canonical)
# ---------------------------------------------------------------------------
def sigma_m_curve(v, sigma_0, sigma_peak):
    v = np.asarray(v, dtype=float)
    return sigma_0 * (V_REF_KMS / v) ** A_SLOPE + sigma_peak * np.exp(
        -((v - V_TARGET_KMS) ** 2) / (2.0 * SIGMA_KMS**2))


def sigma_eff_ours(v, sigma_0, sigma_peak):
    return F_H_CANONICAL**2 * sigma_m_curve(v, sigma_0, sigma_peak)


# ---------------------------------------------------------------------------
# t_cb (their exact formula/unit system from legacy tcb) and geometry helpers
# ---------------------------------------------------------------------------
def t_cb_gyr(sigma_eff_cm2g, rhoss, rss, rhoH, rH):
    """t_cb in Gyr; tau = t/t_cb => tau ~ sigma_eff (Eq 17 in their units)."""
    if sigma_eff_cm2g <= 0.0:
        return math.inf
    reff = (rhoss * rss**3 + CB_ALPHA * rhoH * rH**3 * 0.5) / (
        rhoss * rss**2 + CB_ALPHA * rhoH * rH**2 * 0.5)
    rhoeff = rhoss * rss / reff + CB_GAMMA * rhoH * rH**3 / (reff * (reff + rH) ** 2)
    v = math.sqrt(4.0 * math.pi * GG_REF * (rhoss * rss**2 + CB_ALPHA * rhoH * rH**2 * 0.5))
    return (150.0 / CB_C) / (sigma_eff_cm2g * rhoeff * SIGMA_CONV_REF) / v


def nu_eff_kms(vmax_kms, rhoss, rss, rhoH, rH):
    baryon_factor = math.sqrt(1.0 + (rhoH * rH**2) / (2.0 * rhoss * rss**2))
    return 0.64 * vmax_kms * baryon_factor


# ---------------------------------------------------------------------------
# Profiles and projected mass
# ---------------------------------------------------------------------------
MASS_UNIT = 1.0e10  # CSV Mh/Mb units: 1e10 Msun


def profile_rho_dm(row, tau):
    r = row["r_grid"]
    return rhoDZcore_cal(row["Mh"], row["Ms"], r, row["rhosx"], row["c200"],
                         row["rsx"], min(max(tau, TAU_ZERO_PLUS), TAU_CAP),
                         row["rhoH"], row["rH"], row["rhoss"], row["rss"])


def profile_rho_stars(row, r):
    x = r / row["rH"]
    return row["rhoH"] / (x * (1.0 + x) ** 3)


def m2d_enclosed(rho, r, R_grid):
    """M_2D(<R>) = 4 pi int rho(r) r [r - sqrt(max(r^2-R^2,0))] dr (Eqs 38/39 identity)."""
    out = np.empty_like(R_grid)
    for i, R in enumerate(R_grid):
        kern = r - np.sqrt(np.maximum(r**2 - R**2, 0.0))
        out[i] = 4.0 * math.pi * np.trapezoid(rho * r * kern, r)
    return out


def einstein_radius(row, rho_dm):
    """Isolated-lens tangential critical curve via their Eq (41): alpha(theta)=theta."""
    r = row["r_grid"]
    rho_tot = rho_dm + profile_rho_stars(row, r)
    R_grid = row["R_grid"]
    m2d = m2d_enclosed(rho_tot, r, R_grid)
    rhs = math.pi * SIGMA_CR * R_grid**2
    f = m2d - rhs
    idx = np.where((f[:-1] >= 0.0) & (f[1:] < 0.0))[0]
    if idx.size == 0:
        return None  # no critical curve inside the 3" field
    i = idx[0]
    t = f[i] / (f[i] - f[i + 1])
    R_E = R_grid[i] + t * (R_grid[i + 1] - R_grid[i])
    return R_E / (D_L_KPC * ARCSEC_RAD)  # arcsec


G_MIN = 0.05  # clamp on the effective critical-density factor near host critical curves
TAU_ZERO_PLUS = 1e-12  # same-branch tau->0+ limit (see profile_cdm_ac docstring)


def solve_theta_g(m2d, R_grid, g):
    """Tangential critical crossing M2D(<R>) = pi*Sigma_cr*g*R^2 -> arcsec.
    g = 1 - kappa - gamma (local isothermal patch: 1 - Sigma_host(<R>)/Sigma_cr).
    m2d precomputed: no profile re-integration per view."""
    rhs = math.pi * SIGMA_CR * max(g, G_MIN) * R_grid**2
    f = m2d - rhs
    idx = np.where((f[:-1] >= 0.0) & (f[1:] < 0.0))[0]
    if idx.size == 0:
        return None
    i = idx[0]
    t = f[i] / (f[i] - f[i + 1])
    R_E = R_grid[i] + t * (R_grid[i + 1] - R_grid[i])
    return R_E / (D_L_KPC * ARCSEC_RAD)


def subhalo_lens_quantities(row, rho_dm, g_views):
    """(theta_iso, sigma_iso, sigma_host) with sigma_host = mean over views of
    R_E(view)^2 (arcsec^2 proxy for the sigma_T area integral)."""
    r = row["r_grid"]
    rho_tot = rho_dm + profile_rho_stars(row, r)
    m2d = m2d_enclosed(rho_tot, r, row["R_grid"])
    theta_iso = solve_theta_g(m2d, row["R_grid"], 1.0)
    sigma_iso = theta_iso * theta_iso if theta_iso is not None else None
    vals = [solve_theta_g(m2d, row["R_grid"], g) for g in g_views]
    vals = [v for v in vals if v is not None]
    sigma_host = float(np.mean([v * v for v in vals])) if vals else None
    return theta_iso, sigma_iso, sigma_host


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    rng = np.random.default_rng(SEED)
    out = {"script": Path(__file__).name, "seed": SEED,
           "upstream_repo": "https://github.com/MeiwenYang/BaryonicPSIDM",
           "upstream_commit": UPSTREAM_COMMIT,
           "paper": "arXiv:2611.27249v1 (equations read from arXiv HTML5 LaTeX)",
           "status": "DRAFT channel - not wired into posterior or paper"}

    # ---------------- Validation A: reproduce published Table 1 sigma_eff --------------
    valA = {}
    for key, target in TABLE1_SIGMA_EFF.items():
        p = BENCHMARK_REFERENCE_PARAMETERS[key]
        rhoss, rss, rhoH, rH = p["rhoss"], p["rss"], p["rhoH"], p["rH"]
        # Vmax from Eq (37) inverted: rho_s = (1/G)(Vmax/(1.648 rs))^2
        vmax = 1.648 * (rss * KPC_CM) * math.sqrt(G_CGS * rhoss * MSUNKPC3_TO_GCM3) / 1e5
        nu = nu_eff_kms(vmax, rhoss, rss, rhoH, rH)
        seff = sigma_eff_rutherford(10.7, 505.0, nu)
        valA[key] = {"published": target, "computed": round(seff, 3), "nu_eff_kms": round(nu, 1),
                     "residual_pct": round(100.0 * (seff - target) / target, 1)}
    out["validation_A_sigma_eff"] = valA

    # ---------------- Validation B0: t_cb vs upstream hardcoded example values ----------
    # Note: the hardcoded old-benchmark t_cb values were computed with the sigma actually
    # used in those simulations (xs10 family -> sigma/m = 10, see example filenames),
    # not the Table-1 sigma_eff. Exact reproduction proves the ported formula.
    valB0 = {}
    for key, (rhos, rs, rhoH, rH, s, target) in TCB_EXAMPLE.items():
        mine = t_cb_gyr(s, rhos, rs, rhoH, rH)
        implied_s = s * mine / target
        valB0[key] = {"published": round(target, 4), "computed": round(mine, 4),
                      "assumed_sigma": s, "implied_sigma_for_exact_match": round(implied_s, 4),
                      "residual_pct": round(100.0 * (mine - target) / target, 3)}
    out["validation_B0_tcb"] = valB0

    # ---------------- Validation D: model vs published simulated profiles --------------
    from lib.parametricCoredDZ import rhocbDZ  # the example imports the new model last; it shadows it
    import lib.parametricCoredDZ as _pcore
    import lib.vd_sigma as _vd
    sim_dir = REPO / "data" / "reference" / "baryonic_psidm" / "controlled_simulation_profiles"

    _gamma_order3_original = _vd.dsigma_dr_numerical

    def _gamma_order1(rhoH_rhos, rH_rs):
        """Same helper, logarithmic FIRST derivative convention (matches published
        gamma_sigma,0 values -0.0034..0.2026 and the gate scale gamma*=0.099)."""
        rhos, rs, r = 1.0, 1.0, 0.05
        rhoH, rH = rhoH_rhos * rhos, rH_rs * rs
        func = lambda rr: math.sqrt(_vd.sigma2(rhos, rs, rhoH, rH, rr))
        return derivative(func, r, dx=r * 1e-4, order=1) / func(r) * r

    def set_gamma_mode(mode):
        _vd.dsigma_dr_numerical = _gamma_order1 if mode == "order1" else _gamma_order3_original
        _pcore._legacy.dsigma_dr_numerical = _vd.dsigma_dr_numerical
        _pcore.clear_model_caches()
        _pcore._HALO_PHYSICS_CACHE.clear()
        _pcore._EARLY_JUMP_CACHE.clear()
        _pcore._AC_RECIPE_CACHE.clear()
        _pcore._legacy.ac_cache.clear()

    def published_gamma_case(name):
        b = BENCHMARK_CASES[name]
        return _vd.dsigma_dr_numerical(b["rhoH"] / b["rhos"], b["rH"] / b["rs"])

    def run_valD():
        valD = {}
        for name, b in BENCHMARK_CASES.items():
            tcb = t_cb_gyr(b["s"], b["rhos"], b["rs"], b["rhoH"], b["rH"])
            heps = 0.1 * b["rs"]
            # true simulation snapshot times from the benchmark's vmax.txt (Gyr)
            vt = sim_dir / name / "vmax.txt"
            times = None
            if vt.exists():
                arr = np.genfromtxt(vt, delimiter=",", names=True)
                times = np.atleast_1d(arr["Time"])
            steps, residuals = [], []
            # per-snapshot Hernquist baryon fits (their own fits), not the fixed constants
            hf = sim_dir / name / "hernquist_fit_results.csv"
            hfit = None
            if hf.exists():
                harr = np.genfromtxt(hf, delimiter=",", names=True)
                hfit = (np.atleast_1d(harr["rhoH_fit"]), np.atleast_1d(harr["rH_fit"]))
            used_hfit = 0
            for snap in range(0, b["nsnap"], max(1, b["nsnap"] // 20)):
                p = sim_dir / name / f"prof_bound_halo_snapshot_snap{snap:03d}.txt"
                if not p.exists():
                    continue
                sim_md = sim_mean_density(p, heps)
                if sim_md is None or sim_md <= 0:
                    continue
                t = float(times[snap]) if times is not None and snap < len(times) else b["dt"] * snap
                if hfit is not None and snap < len(hfit[0]) and hfit[0][snap] > 0:
                    rhoH_s, rH_s = float(hfit[0][snap]), float(hfit[1][snap])
                    used_hfit += 1
                else:
                    rhoH_s, rH_s = b["rhoH"], b["rH"]
                model_md = rhocbDZ(heps, b["Mh"], b["Ms"], b["rhos"], b["c200"], b["rs"],
                                   t / tcb, rhoH_s, rH_s)
                if not np.isfinite(model_md) or model_md <= 0:
                    continue  # legacy rhoDZcore out-of-range fractional powers at tiny r
                steps.append((snap, round(t / tcb, 4)))
                residuals.append(abs(model_md / sim_md - 1.0))
            if residuals:
                _, fin_tau = steps[-1]
                valD[name] = {
                    "tcb_gyr": round(tcb, 3), "tau_final": fin_tau,
                    "mean_rel_err": round(float(np.mean(residuals)), 4),
                    "final_rel_err": round(float(residuals[-1]), 4),
                    "max_rel_err": round(float(np.max(residuals)), 4),
                    "n_snaps": len(residuals),
                    "hernquist_snaps": used_hfit,
                }
        return valD

    def sim_mean_density(path, R):
        arr = np.loadtxt(path, comments="#", usecols=(0, 1))
        r, rho = arr[:, 0], arr[:, 1]
        ok = np.isfinite(r) & np.isfinite(rho) & (r > 0)
        r, rho = r[ok], rho[ok]
        edges = np.concatenate([[0.5 * (r[0] + r[1] * 0.0) ],
                                0.5 * (r[:-1] + r[1:]), [r[-1] + 0.5 * (r[-1] - r[-2])]])
        edges[0] = 0.0
        inside = r <= R
        num = np.sum(rho[inside] * (np.minimum(edges[1:][inside], R)**3 - edges[:-1][inside]**3))
        return 3.0 * num / (2.0 * R**3) if R > 0 else None

    set_gamma_mode("order3")
    gamma_order3 = {n: float(published_gamma_case(n)) for n in BENCHMARK_CASES}
    valD_order3 = run_valD()
    set_gamma_mode("order1")
    gamma_order1 = {n: round(float(published_gamma_case(n)), 4) for n in BENCHMARK_CASES}
    valD_order1 = run_valD()
    out["validation_E_gamma_conventions"] = {
        "published_gamma_sigma0": {"BM13": -0.0034, "BM12": 0.0025, "BM12_c": 0.0403,
                                   "BM11": -0.0285, "BM11_c": 0.0999, "BM10_c": 0.2026},
        "shipped_order3_computed": {k: round(v, 4) for k, v in gamma_order3.items()},
        "order1_computed": gamma_order1,
    }
    out["validation_D_model_vs_sim_order3"] = valD_order3
    out["validation_D_model_vs_sim_order1"] = valD_order1
    valD = valD_order1
    out["validation_D_model_vs_sim_0.1rs"] = valD
    # chosen convention for the channel: order1 (log first derivative), evidence = E + D
    out["gamma_convention_choice"] = {
        "mode": "order1",
        "rationale": ("published gamma_sigma,0 values and the fitted gate center gamma*=0.099 "
                      "are on the log-first-derivative scale; shipped order3 helper saturates "
                      "the gate on every configuration"),
    }

    # ---------------- Load published subhalo sample ------------------------------------
    data = np.genfromtxt(CSV, delimiter=",", names=True, dtype=None, encoding="utf-8")
    rows = []
    for rec in data:
        i = int(rec["i"])
        if i == 0:
            continue  # host halo, not a subhalo lens candidate
        row = {k: rec[k] for k in data.dtype.names}
        row["i"] = i
        required = ("tr", "vmax", "rhoss", "rss", "rhoH", "rH", "rhosx", "rsx", "c200", "Mh", "Mb")
        if any(not np.isfinite(row[k]) for k in required):
            continue  # NaN-polluted rows skipped (declared selection rule)
        row["Mh"] = row["Mh"] * MASS_UNIT
        row["Ms"] = row["Mb"] * MASS_UNIT
        rt = row["rt"] if np.isfinite(row["rt"]) else 200.0 * row["rss"]
        R_out = min(max(3.0 * rt, 25.0 * row["rss"]), 2500.0)
        row["r_grid"] = np.logspace(math.log10(0.02), math.log10(R_out), 420)
        row["R_grid"] = np.logspace(math.log10(0.05), math.log10(THETA_MAX_KPC), 640)
        row["nu"] = nu_eff_kms(row["vmax"], row["rhoss"], row["rss"], row["rhoH"], row["rH"])
        rows.append(row)
    out["n_subhalos"] = len(rows)

    # per-subhalo reference-model effective cross sections and elapsed times
    sB = np.array([sigma_eff_rutherford(*MODEL_B, r["nu"]) for r in rows])
    sA = np.array([sigma_eff_rutherford(*MODEL_A, r["nu"]) for r in rows])
    tau_pub = np.array([max(float(r["tr"]), 0.0) for r in rows])
    ages_gyr = np.array([t_cb_gyr(sb, r["rhoss"], r["rss"], r["rhoH"], r["rH"]) * tp
                         for sb, r, tp in zip(sB, rows, tau_pub)])

    def profile_cdm_ac(row):
        """CDM baseline = INITIAL (rhoss,rss) state + model's internal adiabatic
        contraction in the tau->0+ limit -- the same branch of rhoDZcore_cal the SIDM
        side uses. (tau == 0 exactly selects a different internal construction: the bare
        AC profile without any core, which is 25% 'lensingier' and contaminates ratios.)
        The CSV rhosx/rsx fits carry published-SIDM history and must NOT be used here."""
        return rhoDZcore_cal(row["Mh"], row["Ms"], row["r_grid"], row["rhoss"],
                             row["c200"], row["rss"], TAU_ZERO_PLUS, row["rhoH"], row["rH"],
                             row["rhoss"], row["rss"])

    out["validation_B_ages_gyr"] = {
        "median": round(float(np.median(ages_gyr)), 2),
        "p16_p84": [round(float(np.percentile(ages_gyr, 16)), 2),
                    round(float(np.percentile(ages_gyr, 84)), 2)],
        "max": round(float(ages_gyr.max()), 2),
        "n_over_13_gyr": int((ages_gyr > 13.0).sum()),
        "note": "t_i = tau_pub * t_cb; plausibility check, formation-time scale",
    }

    # ---------------- Host halo, 11-view convergence, lens baselines (c2) ---------------
    host = next(({k: rec[k] for k in data.dtype.names} for rec in data if int(rec["i"]) == 0), None)
    host_done = False
    host_info = {}
    views = rng.normal(size=(11, 3))
    views /= np.linalg.norm(views, axis=1)[:, None]
    iso_g = [1.0]

    if host is not None and all(np.isfinite(host[k]) for k in
                                ("Mh", "Mb", "rhoss", "rss", "rhoH", "rH", "c200", "rhosx", "rsx")):
        host["Mh"] = host["Mh"] * MASS_UNIT
        host["Ms"] = host["Mb"] * MASS_UNIT
        r_h = np.logspace(math.log10(0.05), math.log10(4000.0), 1200)
        log_r_h = np.log(r_h)
        host_nu = nu_eff_kms(host["vmax"], host["rhoss"], host["rss"], host["rhoH"], host["rH"])
        host_sB = sigma_eff_rutherford(*MODEL_B, host_nu)
        host_tau = float(host["tr"]) if np.isfinite(host["tr"]) else 0.0

        def host_stars(rr):
            x = rr / host["rH"]
            return host["rhoH"] / (x * (1.0 + x) ** 3)

        def host_profile(rhosx, rsx, tau_h):
            rho = rhoDZcore_cal(host["Mh"], host["Ms"], r_h, rhosx, host["c200"], rsx,
                                min(max(tau_h, TAU_ZERO_PLUS), TAU_CAP), host["rhoH"],
                                host["rH"], host["rhoss"], host["rss"])
            return np.maximum(rho, 0.0) + host_stars(r_h)

        def column_sigma(rho_tot, Rq):
            z = np.concatenate([[0.0], np.logspace(math.log10(0.05), math.log10(3900.0), 260)])
            rq = np.sqrt(Rq * Rq + z * z)
            m = rq <= r_h[-1]
            if m.sum() < 3:
                return 0.0
            rho_q = np.exp(np.interp(np.log(rq[m]), log_r_h,
                                     np.log(np.maximum(rho_tot, 1e-40))))
            return 2.0 * np.trapezoid(rho_q, z[m])

        host_pos = np.array([host["X"], host["Y"], host["Z"]], dtype=float)

        def rel_pos(row):
            """CSV X/Y/Z are box coordinates; the host center is row 0's position."""
            P = np.array([row["X"], row["Y"], row["Z"]], dtype=float)
            return P - host_pos

        def g_views_for(rho_tot):
            outs = []
            for row in rows:
                P = rel_pos(row)
                if not np.all(np.isfinite(P)):
                    outs.append(list(iso_g))  # declared fallback: isolated
                    continue
                gs = []
                for v in views:
                    Rp = P - np.dot(P, v) * v
                    Rp = max(float(np.linalg.norm(Rp)), 3.0)  # kpc floor: baryon-core interior
                    kap = column_sigma(rho_tot, Rp) / SIGMA_CR
                    gs.append(max(1.0 - kap, G_MIN))
                outs.append(gs)
            return outs

        def median_kappa(rho_tot):
            ks = []
            for row in rows:
                P = rel_pos(row)
                if np.all(np.isfinite(P)):
                    for v in views:
                        Rp = max(float(np.linalg.norm(P - np.dot(P, v) * v)), 3.0)
                        ks.append(column_sigma(rho_tot, Rp) / SIGMA_CR)
            return round(float(np.median(ks)), 3) if ks else None

        rho_h_cdm = host_profile(host["rhoss"], host["rss"], TAU_ZERO_PLUS)
        rho_h_sidmB = host_profile(host["rhosx"], host["rsx"], host_tau)
        host_tau_A = host_tau * sigma_eff_rutherford(*MODEL_A, host_nu) / max(host_sB, 1e-12)
        rho_h_sidmA = host_profile(host["rhosx"], host["rsx"], host_tau_A)
        gC = g_views_for(rho_h_cdm)
        gB = g_views_for(rho_h_sidmB)
        gA = g_views_for(rho_h_sidmA)
        host_info = {
            "host_nu_kms": round(float(host_nu), 1),
            "host_sigma_B_cm2g": round(float(host_sB), 4),
            "host_tau": round(host_tau, 3),
            "median_kappa_CDM": median_kappa(rho_h_cdm),
            "median_kappa_SIDM_B": median_kappa(rho_h_sidmB),
            "n_views": 11, "R_floor_kpc": 3.0, "G_MIN": G_MIN,
        }
        host_done = True
        clear_model_caches()

    def profile_ours(row, tau):
        """Our-model SIDM profile: INITIAL (rhoss,rss) state + model-internal adiabatic
        contraction + our tau. The CSV rhosx/rsx fits must NOT be used here -- they carry
        the published run's own SIDM history, which our model did not produce (double-count)."""
        return rhoDZcore_cal(row["Mh"], row["Ms"], row["r_grid"], row["rhoss"],
                             row["c200"], row["rss"], min(max(tau, TAU_ZERO_PLUS), TAU_CAP),
                             row["rhoH"], row["rH"], row["rhoss"], row["rss"])

    theta_cdm, theta_B, theta_A = [], [], []
    sigC_iso, sigC_h, sigB_iso, sigB_h, sigA_iso, sigA_h = [], [], [], [], [], []
    tau_A = tau_pub * sA / np.maximum(sB, 1e-12)
    for i, (r, tp) in enumerate(zip(rows, tau_pub)):
        t1, s1i, s1h = subhalo_lens_quantities(r, profile_cdm_ac(r), gC[i] if host_done else iso_g)
        t2, s2i, s2h = subhalo_lens_quantities(r, profile_rho_dm(r, tp), gB[i] if host_done else iso_g)
        t3, s3i, s3h = subhalo_lens_quantities(r, profile_rho_dm(r, tau_A[i]),
                                               gA[i] if host_done else iso_g)
        theta_cdm.append(t1); sigC_iso.append(s1i); sigC_h.append(s1h)
        theta_B.append(t2); sigB_iso.append(s2i); sigB_h.append(s2h)
        theta_A.append(t3); sigA_iso.append(s3i); sigA_h.append(s3h)

    def ggsl_ratio(sigma_s, sigma_c, theta_s, theta_c):
        sel_s = [s for s, t in zip(sigma_s, theta_s)
                 if s is not None and t is not None and 0.5 < t <= 3.0]
        sel_c = [s for s, t in zip(sigma_c, theta_c)
                 if s is not None and t is not None and 0.5 < t <= 3.0]
        num = sum(sel_s)
        den = sum(sel_c)
        return (num / den if den > 0 else None), len(sel_s), len(sel_c)

    sig_cdm_used = sigC_h if host_done else sigC_iso

    def scenario_lens(fn):
        """Our-model response for a sigma curve fn(v): subhalos AND host evolved under it."""
        s_ours = np.array([sigma_eff_from_curve(fn, r["nu"]) for r in rows])
        tau_ours = tau_pub * s_ours / np.maximum(sB, 1e-12)
        g_ours = None
        if host_done:
            s_h = sigma_eff_from_curve(fn, host_nu)
            g_ours = g_views_for(host_profile(host["rhoss"], host["rss"],
                                              host_tau * s_h / max(host_sB, 1e-12)))
        theta_ours, sig_ours = [], []
        for i, (r, t) in enumerate(zip(rows, tau_ours)):
            t2, s2i, s2h = subhalo_lens_quantities(r, profile_ours(r, t),
                                                   g_ours[i] if g_ours else iso_g)
            theta_ours.append(t2); sig_ours.append(s2h if g_ours else s2i)
        ratio, n_sel, _ = ggsl_ratio(sig_ours, sig_cdm_used, theta_ours, theta_cdm)
        clear_model_caches()
        return s_ours, tau_ours, theta_ours, sig_ours, ratio, n_sel

    rB_iso, _, _ = ggsl_ratio(sigB_iso, sigC_iso, theta_B, theta_cdm)
    rA_iso, _, _ = ggsl_ratio(sigA_iso, sigC_iso, theta_A, theta_cdm)
    rB_h, nB, nC = ggsl_ratio(sigB_h if host_done else sigB_iso, sig_cdm_used, theta_B, theta_cdm)
    rA_h, nA, _ = ggsl_ratio(sigA_h if host_done else sigA_iso, sig_cdm_used, theta_A, theta_cdm)
    out["validation_C_ggsl_proxy"] = {
        "isolated_model_B": rB_iso, "isolated_model_A": rA_iso,
        "with_host_model_B": rB_h if host_done else None,
        "with_host_model_A": rA_h if host_done else None,
        "n_selected_SIDM_B": nB, "n_selected_SIDM_A": nA, "n_selected_CDM": nC,
        "published_halo1_B": PUBLISHED_HALO1_RATIOS["B_w120_sigma70"],
        "published_halo1_A": PUBLISHED_HALO1_RATIOS["A_w500_sigma20"],
        "host": host_info,
        "note": ("11-view host convergence via mean line-of-sight column density of the "
                 "host (Hernquist baryons + DM profile, CDM vs SIDM host); sigma_T proxied "
                 "by view-mean R_E^2; subhalo-host arc selection still proxied"),
    }

    # ---------------- Our model: scenarios ---------------------------------------------
    K = PAIRING_K_LEGACY_TO_CANONICAL
    scenarios = {
        "canonical_live": (SIGMA_0_CM2_PER_G, SIGMA_PEAK_CM2_PER_G),
        "t88ce_MAP_bg": (0.05475434723772094 * K, SIGMA_PEAK_CM2_PER_G),
        "t88ce_p16_bg": (0.06168374022185765 * K, SIGMA_PEAK_CM2_PER_G),
        "t88ce_median_bg": (0.2265391563165756 * K, SIGMA_PEAK_CM2_PER_G),
        "t88ce_p84_bg": (0.28126594446945535 * K, SIGMA_PEAK_CM2_PER_G),
        "no_peak_nuisance": (SIGMA_0_CM2_PER_G, SIGMA_PEAK_CM2_PER_G_NUISANCE),
        "flat_peak_047_floor": (0.47 * K, SIGMA_PEAK_CM2_PER_G),
    }
    results = {}
    for name, (s0, spk) in scenarios.items():
        fn = lambda v, s0=s0, spk=spk: sigma_eff_ours(v, s0, spk)
        s_ours, tau_ours, theta_ours, sig_ours, ratio, n_sel = scenario_lens(fn)
        # bootstrap over subhalos (sigma sums, selection frozen on theta_iso)
        maskS = np.array([t is not None and 0.5 < t <= 3.0 for t in theta_ours])
        maskC = np.array([t is not None and 0.5 < t <= 3.0 for t in theta_cdm])
        s_arr = np.array([s if s is not None else 0.0 for s in sig_ours])
        c_arr = np.array([s if s is not None else 0.0 for s in sig_cdm_used])
        idx_all = np.arange(len(rows))
        boots = []
        for _ in range(1000):
            pick = rng.choice(idx_all, size=len(rows), replace=True)
            den = c_arr[pick][maskC[pick]].sum()
            if den > 0:
                boots.append(s_arr[pick][maskS[pick]].sum() / den)
        boots = np.array(boots)
        results[name] = {
            "R_GGSL": ratio,
            "R_boot_16_84": [round(float(np.percentile(boots, 16)), 4),
                             round(float(np.percentile(boots, 84)), 4)] if boots.size else None,
            "n_selected_SIDM": n_sel,
            "sigma_eff_lens_band_cm2g_p16_p50_p84": [round(float(np.percentile(s_ours, q)), 6)
                                                     for q in (16, 50, 84)],
            "tau_ours_median": round(float(np.median(tau_ours)), 6),
        }
        clear_model_caches()

    # required-boost scan: multiply canonical sigma_eff curve by k until R >= 1.43
    def ratio_at_k(k):
        fn = lambda v: k * sigma_eff_ours(v, SIGMA_0_CM2_PER_G, SIGMA_PEAK_CM2_PER_G)
        return scenario_lens(fn)[4]
    lo, hi = None, None  # log10 k bracket
    ks = {round(10 ** k, 3): ratio_at_k(10 ** k) for k in [1, 2, 3, 4]}
    kstar = None
    prev_k, prev_v = None, None
    for kx in sorted(ks):
        vx = ks[kx]
        if vx is None:
            continue
        if prev_v is not None and prev_v < 1.43 <= vx:
            lo, hi = math.log10(prev_k), math.log10(kx)
            break
        prev_k, prev_v = kx, vx
    if lo is None and prev_v is not None and prev_v < 1.43:
        # monotone R(k): if even 1e4 does not reach 1.43, kstar stays None (reported)
        pass
    if lo is not None:
        for _ in range(12):
            mid = 0.5 * (lo + hi)
            if ratio_at_k(10 ** mid) >= 1.43:
                hi = mid
            else:
                lo = mid
        kstar = 10 ** hi
    out["our_model_scenarios"] = results
    out["required_boost_scan"] = {"k_vs_R": ks, "k_star_for_R_ge_1.43": kstar,
                                  "note": "k multiplies the whole canonical sigma_eff curve"}

    # epistemic status of the data point (verbatim caveat anchor in registry)
    out["data_point_status"] = {
        "published_sidm_prediction_band": [1.43, 2.65],
        "observed_excess_status": ("'a reduced, methodology-dependent excess of up to a factor of "
                                   "about 2-3, with its magnitude remaining under debate' "
                                   "(2611.27249 Sec I, verbatim)"),
        "candidate_excess_source_resolved": "arXiv:2608.30079 Roche et al. 2026 = their ref [24] (resolved 2026-11-26 from 2611.27249 reference list; KB to_verify/2608.30079_roche_2026_ggsl_host_dependence.md); earlier guess arXiv:2309.05799 = Meneghetti+2023 = their ref [21]",
        "adoption_gate": "record-only; not a likelihood until the excess magnitude settles",
    }
    out["limits_declared"] = [
        "host convergence/shear via mean line-of-sight column density, 11 random views, "
        "g clamped at G_MIN=0.05; subhalo-host arc selection (their 0.18-0.58 arcsec^2 cuts) "
        "still proxied",
        "sigma_T proxied by view-mean R_E^2 (calibrated to their own Table 1 ratios, residual 1-13%)",
        "single cluster (TNG300-1 main0 published subhalo CSV), not three clusters",
        "our sigma(v) treated as angle-integrated transport cross section in the v^5-f average",
        "posterior scenarios vary background amplitude only; peak amplitude held canonical",
    ]
    out["wall_time_s"] = round(time.time() - t0, 1)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")

    # console report (ASCII only)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("== Validation A: sigma_eff vs published Table 1 ==")
    for k, v in valA.items():
        print(f"  {k:7s} published {v['published']:5.2f} computed {v['computed']:5.2f} "
              f"residual {v['residual_pct']:+6.1f}%  nu_eff {v['nu_eff_kms']:7.1f} km/s")
    print("== Validation B0: t_cb Gyr vs upstream example ==")
    for k, v in valB0.items():
        print(f"  {k:9s} published {v['published']:10.4f} computed {v['computed']:10.4f} "
              f"residual {v['residual_pct']:+.3f}%")
    print("== Validation D: model vs published sim (<0.1 rs mean density) ==")
    for mode, vd in (("order3", valD_order3), ("order1", valD_order1)):
        print(f"  -- gamma convention: {mode}")
        for k, v in vd.items():
            print(f"  {k:7s} tcb {v['tcb_gyr']:9.3f} Gyr tau_final {v['tau_final']:6.4f} "
                  f"mean_err {v['mean_rel_err']*100:6.2f}% final {v['final_rel_err']*100:6.2f}% "
                  f"max {v['max_rel_err']*100:6.2f}% n {v['n_snaps']}")
    print("== Validation E: gamma_sigma computed under both conventions ==")
    print("  published :", out["validation_E_gamma_conventions"]["published_gamma_sigma0"])
    print("  order3    :", out["validation_E_gamma_conventions"]["shipped_order3_computed"])
    print("  order1    :", out["validation_E_gamma_conventions"]["order1_computed"])
    print("== Validation B: implied elapsed times (Gyr) ==", out["validation_B_ages_gyr"])
    print("== Validation C: GGSL proxy on their tau ==", json.dumps(out["validation_C_ggsl_proxy"], indent=1))
    print("== Our-model scenarios ==")
    for name, v in results.items():
        print(f"  {name:20s} R={v['R_GGSL'] if v['R_GGSL'] is None else round(v['R_GGSL'],4)} "
              f"boot={v['R_boot_16_84']} nSIDM={v['n_selected_SIDM']} "
              f"sigma_eff_lens={v['sigma_eff_lens_band_cm2g_p16_p50_p84']} tau={v['tau_ours_median']}")
    print("== Boost scan ==", json.dumps(out["required_boost_scan"], indent=1))
    print(f"Sigma_cr = {SIGMA_CR:.3e} Msun/kpc^2; D_l={D_L_KPC:.1f} Mpc; wrote {OUT_JSON}")


if __name__ == "__main__":
    main()
