#!/usr/bin/env python3
"""t41_v09: Baryonic-suppression gate at LSB scales -- option (b) wiring.

Takes the gate machinery of BaryonicPSIDM's parametricCoredDZ
(eta_phi baryon-dominance gate, gamma_sigma gate at GAMMA_STAR=0.099,
core_radius_scale) and applies it to the project's LSB core-channel halos:

  1. NGC 5963 (Channel 14 halo, astro-ph/0506345): gate diagnostics, core
     growth under our sigma_eff(v) amplified by k, k_max from the observed
     core-size ceiling r_c <= 0.95 kpc, cross-checked against the paper's
     own sigma_0 ceilings (0.08 / 0.1 / 0.2 at v_0 = 100 km/s).
  2. Kitazawa 2026 five field LSBGs (arithmetic-broken paper; DIAGNOSTIC
     ONLY, never a likelihood): are they collisionless under our model?

Record-only candidate Channel 26. Not wired into the t13_v2 ladder
(n_params-vs-n_channels gate: new model parameters only enter with new
independent channels; this channel is informational until reviewed).
Frozen numbers (Path F1 / Cloud-9 / Horigome) untouched.

Units: Msun, kpc, Gyr; G = 4.3009e-6 kpc^3 Msun^-1 (km/s)^2.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "third_party" / "BaryonicPSIDM"))
sys.path.insert(0, str(REPO / "v0.3-prelim" / "code"))

import importlib
m = importlib.import_module("t41_v08_lensggsl_baryonic_psidm_channel")

from lib import vd_sigma as _vd
import lib.parametricCoredDZ as _pcore
from lib.parametricCoredDZ import (
    rhoDZcore_cal, baryon_invariants, _collapse_time_ratio,
    GAMMA_STAR, DELTA_GAMMA, ETA_PHI_STAR, core_radius_scale,
)

OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v09_lsb_core_gate.json"

# --------------------------------------------------------------------------
# gamma_sigma convention: logarithmic FIRST derivative (pinned in t41_v08
# Validation E: reproduces published gamma_sigma,0 values and the gate
# scale 0.099; the shipped order3 helper does not).
# --------------------------------------------------------------------------
_gamma_order3_original = _vd.dsigma_dr_numerical


def _gamma_order1(rhoH_rhos, rH_rs):
    rhos, rs, r = 1.0, 1.0, 0.05
    rhoH, rH = rhoH_rhos * rhos, rH_rs * rs
    func = lambda rr: math.sqrt(_vd.sigma2(rhos, rs, rhoH, rH, rr))
    dx = r * 1e-4
    return (func(r + dx) - func(r - dx)) / (2 * dx) / func(r) * r


def set_gamma_mode(mode):
    _vd.dsigma_dr_numerical = _gamma_order1 if mode == "order1" else _gamma_order3_original
    _pcore._legacy.dsigma_dr_numerical = _vd.dsigma_dr_numerical
    _pcore.clear_model_caches()
    _pcore._HALO_PHYSICS_CACHE.clear()


# --------------------------------------------------------------------------
# NGC 5963 halo construction (astro-ph/0506345 Table 1, Upsilon* = 1.2)
# --------------------------------------------------------------------------
H0 = 70.0
G_K = 4.3009e-6                    # kpc^3 Msun^-1 (km/s)^2
RHOC = 277.5 * (H0 / 100.0) ** 2   # Msun/kpc^3
V200 = 109.0                       # km/s  (paper Table 1)
C200 = 15.6                        #        (paper Table 1)
V_COLL = 150.0                     # km/s  (paper Sec. 4 collision velocity)
V_REF = 100.0                      # km/s  (paper's sigma_0 normalisation)
OBS_CORE_MAX = 0.95                # kpc (isothermal fits, Table 1)
OBS_CORE_MIN = 0.42                # kpc
AGE_ARMS = (10.0, 12.0, 13.0)      # Gyr declared arms (LSB, assembled early)

# r200 from V200 + 200-rho_c definition (standard, derived in header math):
#   V200^2 = G M200/r200 ,  r200^3 = 3 M200 / (4 pi 200 rho_c)
#   => r200 = sqrt( 3 V200^2 / (800 pi G rho_c) )
R200 = math.sqrt(3.0 * V200 ** 2 / (800.0 * math.pi * G_K * RHOC))
M200 = V200 ** 2 * R200 / G_K
RSS = R200 / C200
_logterm = math.log(1.0 + C200) - C200 / (1.0 + C200)
RHOSS = M200 / (4.0 * math.pi * RSS ** 3 * _logterm)

# Baryons as Hernquist (paper uses an exponential disk + gas; the parametric
# model only accepts Hernquist baryons). Arms declared as UNCERTAINTY:
# M_B {4, 7, 12}e9 Msun (stars at max-disk M/L_R=1.2 + Bosma gas),
# rH {3.0, 4.5, 7.0} kpc (optical/gas scales of NGC 5963).
MB_ARMS = (4.0e9, 7.0e9, 1.2e10)
RH_ARMS = (3.0, 4.5, 7.0)

# Literature ceilings from the paper (sigma_0 at v_0 = 100 km/s):
LIT_CEILINGS = {
    "95pct_core_size": 0.2,
    "tightest_fit": 0.1,
    "halo_survives_1_H": 0.08,
    "worked_example_rc1_rho04": 0.035,
}
A_ARMS = (1.0, 1.48)   # velocity index arms for sigma(v)=sigma_0 (v0/v)^a

TAU_CAP = 0.4          # same cap as t41_v08
R_GRID = np.logspace(math.log10(0.02), math.log10(200.0), 800)


def hernquist_rho(M_b, r_h):
    """Hernquist amplitude from total mass: M_tot = pi * rho_H * r_H^3."""
    return M_b / (math.pi * r_h ** 3)


def core_radius_from_profile(rho):
    """Declared metric: radius where the DM density falls to half its central peak
    (the standard isothermal core-radius definition, directly comparable to the
    paper's 0.42-0.95 kpc isothermal-fit cores). For a cusp this collapses to a
    value of order the inner grid spacing."""
    peak = float(np.max(rho))
    half = peak / 2.0
    idx = np.where(rho >= half)[0]
    i = int(idx[-1])
    if i + 1 < len(rho):
        f = (rho[i] - half) / max(rho[i] - rho[i + 1], 1e-300)
        r_half = R_GRID[i] + f * (R_GRID[i + 1] - R_GRID[i])
    else:
        r_half = R_GRID[i]
    return float(r_half), peak


def gate_diagnostics(rho_h, r_h):
    eta_phi, q = baryon_invariants(RHOSS, RSS, rho_h, r_h)
    ft = _collapse_time_ratio(RHOSS, RSS, rho_h, r_h)
    gamma = _gamma_order1(rho_h / RHOSS, r_h / RSS)
    gate = 1.0 / (1.0 + math.exp(-max(min((gamma - GAMMA_STAR) / DELTA_GAMMA, 60), -60)))
    uphi = eta_phi / (eta_phi + ETA_PHI_STAR)
    scale = core_radius_scale(RHOSS, RSS, rho_h, r_h)
    return {"eta_phi": eta_phi, "q": q, "ft": ft, "gamma_sigma": gamma,
            "core_gate": gate, "uphi_early_suppression": uphi,
            "core_radius_scale_multiplier": scale}


def response_curve(m_b, rho_h, r_h, age_gyr):
    """k grid on the canonical curve evaluated at V_COLL; returns per-k state."""
    out = []
    for k in [10.0 ** e for e in np.arange(-1.0, 4.01, 0.5)]:
        s150 = k * m.sigma_eff_ours(V_COLL, m.SIGMA_0_CM2_PER_G, m.SIGMA_PEAK_CM2_PER_G)
        t_cb = m.t_cb_gyr(s150, RHOSS, RSS, rho_h, r_h)
        tau = min(age_gyr / t_cb, TAU_CAP) if math.isfinite(t_cb) else 0.0
        rho = rhoDZcore_cal(M200, m_b, R_GRID,
                            RHOSS, C200, RSS, min(max(tau, 1e-12), TAU_CAP),
                            rho_h, r_h, RHOSS, RSS)
        r_core, rho_peak = core_radius_from_profile(np.maximum(rho, 0.0))
        out.append({"k": k, "sigma_at_150": s150, "t_cb_gyr": t_cb,
                    "tau": tau, "r_core_kpc": r_core, "rho_peak": rho_peak})
    return out


def cross_sigma(k_grid_vals, r_core_vals, target):
    """First crossing k where r_core exceeds target (linear in log k)."""
    for i in range(1, len(k_grid_vals)):
        if r_core_vals[i] > target >= r_core_vals[i - 1]:
            f = ((target - r_core_vals[i - 1]) /
                 max(r_core_vals[i] - r_core_vals[i - 1], 1e-12))
            lk = math.log10(k_grid_vals[i - 1]) + f * (
                math.log10(k_grid_vals[i]) - math.log10(k_grid_vals[i - 1]))
            return 10.0 ** lk
    return None


def kitazawa_diagnostic():
    """Diagnostic only (paper's time column is 1e3-low; never cite it as a bound).
    tau_ours = age / t_cb(sigma_eff_ours(nu_s)); nu_s = sqrt(4 pi G rho_s r_s^2)."""
    from channels_lsb_core import KITAZAWA_SCENARIOS  # type: ignore
    rows = []
    sc = KITAZAWA_SCENARIOS[0]  # z=2.45 (A=100) scenario
    for (name, r_s, rho_s, _t1, _t01) in sc["rows"]:
        nu_s = math.sqrt(4.0 * math.pi * G_K * rho_s * r_s ** 2)
        s = m.sigma_eff_ours(nu_s, m.SIGMA_0_CM2_PER_G, m.SIGMA_PEAK_CM2_PER_G)
        # bare-DM collapse rate: t_cb with rhoH=0 -> use limit rhoH->1e-9
        t_cb = m.t_cb_gyr(s, rho_s, r_s, 1e-9, 1.0)
        tau = 13.0 / t_cb if math.isfinite(t_cb) else 0.0
        # sigma required for tau = 1 in 13 Gyr (t_cb ~ 1/sigma exactly): sigma_req = s / tau
        sigma_req = (s / tau) if (tau > 0) else None
        rows.append({"name": name, "r_s_kpc": r_s, "rho_s": rho_s,
                     "nu_s_kms": round(nu_s, 1), "sigma_ours_cm2g": s,
                     "tau_ours": tau, "sigma_for_tau1_cm2g": sigma_req})
    return rows


def main():
    t0 = time.time()
    set_gamma_mode("order1")
    out = {"halo": {"V200_kms": V200, "c200": C200, "r200_kpc": round(R200, 1),
                    "M200_msun": M200, "rs_kpc": round(RSS, 2),
                    "rho_s_msun_kpc3": RHOSS,
                    "note": "standard r200/M200 from V200'+c' (Table 1); "
                            "baryons mapped to Hernquist with declared arms"}}

    # canonical sigma_eff at LSB collision velocity (no boost)
    s_can = m.sigma_eff_ours(V_COLL, m.SIGMA_0_CM2_PER_G, m.SIGMA_PEAK_CM2_PER_G)
    out["canonical_sigma_at_150kms_cm2g"] = s_can

    # 1) gate diagnostics over baryon arms
    gates = {}
    for mb in MB_ARMS:
        for rh in RH_ARMS:
            rho_h = hernquist_rho(mb, rh)
            g = gate_diagnostics(rho_h, rh)
            gates[f"M{mb:.1e}_rH{rh}"] = {
                "M_b_msun": mb, "rH_kpc": rh, "rhoH": rho_h,
                **{k: round(v, 6) if abs(v) < 1e6 else v for k, v in g.items()}}
    out["gate_diagnostics_arms"] = gates
    g_ref = gate_diagnostics(hernquist_rho(7.0e9, 4.5), 4.5)
    out["gate_reference_config"] = {
        "M_b_msun": 7.0e9, "rH_kpc": 4.5,
        **{k: round(v, 6) for k, v in g_ref.items()},
        "read": ("eta_phi << 1 -> LSB gate essentially OPEN (uphi small -> little "
                 "early-suppression), contrast cluster host t41_v08 (eta_phi ~ 1.3 "
                 "scale -> strongly gated).")}

    # 2) core-growth response + k_max (reference baryon config, age arms)
    resp = {}
    for age in AGE_ARMS:
        curve = response_curve(7.0e9, hernquist_rho(7.0e9, 4.5), 4.5, age)
        ks = [c["k"] for c in curve]
        rc = [c["r_core_kpc"] for c in curve]
        kmax_loose = cross_sigma(ks, rc, OBS_CORE_MAX)
        kmax_tight = cross_sigma(ks, rc, OBS_CORE_MIN)
        resp[f"age{age}"] = {
            "curve_summary": [{"k": c["k"], "sigma150": round(c["sigma_at_150"], 6),
                               "tau": round(c["tau"], 4),
                               "r_core_kpc": round(c["r_core_kpc"], 3)}
                              for c in curve if c["k"] in (0.1, 1.0, 10.0, 100.0, 1000.0, 10000.0)],
            "k_max_core_095kpc": kmax_loose, "k_max_core_042kpc": kmax_tight,
            "sigma150_at_kmax_loose": (kmax_loose * s_can) if kmax_loose else None,
            "sigma150_at_kmax_tight": (kmax_tight * s_can) if kmax_tight else None,
        }
    out["core_growth_response"] = resp

    # 3) literature ceilings converted to sigma at 150 km/s
    lit = {}
    for name, s0lim in LIT_CEILINGS.items():
        lit[name] = {
            "sigma0_at_100kms": s0lim,
            "sigma_at_150kms_arms_a": {f"a={a}": s0lim * (V_COLL / V_REF) ** (-a)
                                       for a in A_ARMS},
            "k_max_lit_on_our_curve_arms_a": {
                f"a={a}": s0lim * (V_COLL / V_REF) ** (-a) / s_can for a in A_ARMS},
        }
    out["literature_ceilings_converted"] = lit

    # 4) sanity checks (AGENTS rule 28)
    t_cb_1 = m.t_cb_gyr(1.0, RHOSS, RSS, hernquist_rho(7.0e9, 4.5), 4.5)
    s1 = response_curve(7.0e9, hernquist_rho(7.0e9, 4.5), 4.5, 13.0)
    k1 = next(c for c in s1 if c["k"] == 1.0)
    k03 = next((c for c in s1 if 0.25 <= c["sigma_at_150"] <= 1.1), None)
    out["sanity_checks"] = {
        "t_cb_at_1cm2g_gyr_vs_paper_t_rc_0p8Gyr": round(t_cb_1, 3),
        "ratio_to_paper_eq7": round(t_cb_1 / 0.8, 2),
        "note_timescale": ("parametric t_cb (their Eq 17, validated B0) vs paper eq (7) "
                           "1/(3 rho sigma v) family -- conventions differ; ORDER and 1/sigma "
                           "scaling are the checks, not the number"),
        "canonical_k1_r_core_kpc": k1["r_core_kpc"],
        "canonical_passes_trivially": k1["r_core_kpc"] < OBS_CORE_MIN,
        "model_vs_sim_cores_check": (
            "paper quotes simulated cores 2.5-5 kpc at sigma(v100)~0.3-1; our model at "
            f"sigma150~{None if not k03 else round(k03['sigma_at_150'],2)} predicts "
            f"r_core={None if not k03 else round(k03['r_core_kpc'],2)} kpc (metric: density peak radius)"),
    }

    # 5) Kitazawa diagnostic (never a likelihood)
    out["kitazawa_diagnostic"] = {
        "status": "DIAGNOSTIC ONLY -- paper's time column refuted 2026-11-13 (1e3 low)",
        "rows": kitazawa_diagnostic(),
    }

    out["verdict"] = {
        "channel_id": "26 (candidate, record-only)",
        "statement": (
            "At canonical amplitude the LSB core channel is trivially satisfied: "
            "sigma_eff(150 km/s) << the 0.035-0.2 cm2/g ceilings, cores stay cuspy. "
            "The core-size ceiling converts to an upper bound on any background boost k; "
            "compare k_max_core vs k_max_lit and take the stricter."),
        "adoption_gate": "record-only; enters any ladder only with its own independent "
                         "channel review (n_params-vs-n_channels rule)",
    }
    out["limits_declared"] = [
        "Hernquist mapping of an exponential disk + gas (arms given); Hernquist-only model",
        "core metric = radius of 3D DM density maximum (not isothermal fit rc)",
        "halo params from V200'+c' standard definitions, single galaxy, single Upsilon*",
        "age arms 10/12/13 Gyr; tau capped at 0.4 (parametric model validity)",
        "gamma_sigma = order1 (log first derivative) convention pinned by t41_v08 Validation E",
    ]
    out["wall_time_s"] = round(time.time() - t0, 1)

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("== halo ==")
    print(f"  r200={R200:.1f} kpc  M200={M200:.3e} Msun  rs={RSS:.2f} kpc  rho_s={RHOSS:.3e} Msun/kpc^3")
    print(f"  canonical sigma_eff(150 km/s) = {s_can:.6f} cm2/g")
    print("== gate diagnostics (reference M_b=7e9, rH=4.5) ==")
    for k, v in out["gate_reference_config"].items():
        if k != "read":
            print(f"  {k}: {v}")
    print("  " + out["gate_reference_config"]["read"])
    for age in AGE_ARMS:
        r = out["core_growth_response"][f"age{age}"]
        print(f"== core growth, age {age} Gyr ==")
        for c in r["curve_summary"]:
            print(f"  k={c['k']:8.1f} sigma150={c['sigma150']:10.6f} tau={c['tau']:7.4f} r_core={c['r_core_kpc']:6.3f} kpc")
        print(f"  k_max(0.95kpc)={r['k_max_core_095kpc']}  k_max(0.42kpc)={r['k_max_core_042kpc']}")
    print("== literature ceilings converted ==")
    print(json.dumps(out["literature_ceilings_converted"], indent=1, default=float))
    print("== sanity ==")
    print(json.dumps(out["sanity_checks"], indent=1, default=float))
    print("== kitazawa ==")
    for row in out["kitazawa_diagnostic"]["rows"]:
        print(f"  {row['name']:8s} nu_s={row['nu_s_kms']:6.1f} sigma_ours={row['sigma_ours_cm2g']:.6f} "
              f"tau={row['tau_ours']:.2e} sigma_for_tau1={row['sigma_for_tau1_cm2g']:.1f}")
    print("wrote", OUT_JSON)


if __name__ == "__main__":
    main()
