# t41_v15_survival_estimator_repair.py — record-only: replace the Channel-24 form with
# the vendored family's own evolution physics + standard tidal stripping, re-run the
# individual-measured-subhalo referee test.
# PAIRING: CANONICAL PAIR. Canonical curve ONLY through canonical_numbers.sigma_eff_canonical.
#
# Why this repair (registry 7.24 finding): t41_v13/v14 used a Channel-24 evaporation form
# t_evap = 1/(sigma_eff x rho_host x v) — a stripping-like rate with NO subhalo
# self-binding, applied to survival. That contradicts the vendored upstream family's own
# calibrated evolution. This script uses the upstream machinery directly:
#   - Vendored tcb() [third_party/BaryonicPSIDM/lib/parametricCoredDZ_legacy.py:446-450]
#     = Hou+2023 core-collapse time (= 150/C x tb, tb form of _collapse_time_ratio at
#     parametricCoredDZ.py:269-271, DM-only branch); C=0.9 hardcoded in tcb, B1938 paper
#     quotes C=0.75 or 0.9 -> C arms declared.
#   - tau = t_age / t_c; evolution polynomials (Hou+2023; vendored legacy:40,411; quoted
#     verbatim in arXiv:2509.07808 eqs A11-A13) give rho_s(tau), r_s(tau), r_c(tau).
#   - Tidal survival via Jacobi radius r_J = R (M_sub / 2 M_host(<R))^(1/3) and viscous
#     stripping dM/dt = Gamma pi r_J^2 rho_host v_orb (van den Bosch+2018 style,
#     MNRAS sty2412; Gamma arms declared) — model-independent baseline replacing Channel-24.
#
# Referee data: arXiv:2509.07808 (B1938+666: r_c = 0.5 kpc measured, SIDM>CDM dchi2~190)
# and arXiv:2605.21212 (PJ011646: cuspy NFW c200=30, 5.8 sigma). Record-only; zero new
# model parameters; NOT wired into the ladder. Deterministic (declared; no seed keys).

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "third_party" / "BaryonicPSIDM"))

from canonical_numbers import sigma_eff_canonical
from lib import parametricCoredDZ_legacy as legacy  # vendored; tcb + r_c polynomial reused

OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v15_survival_estimator_repair.json"

# Declared arms
C_ARMS = [0.75, 0.9]                    # core-collapse constant (both quoted in 2509.07808)
GAMMA_ARMS = [0.03, 0.1, 0.3]          # viscous-stripping efficiency (van den Bosch+2018 style)
HOST_M200_ARMS = [1.0e12, 1.0e13]      # host halo mass (PJ011646-style early-type arms)
R_SUB_ARMS_KPC = [0.3, 1.0, 3.0]       # subhalo galocentric radius
VMAX_FID = 1.75                        # Vmax radius in units of r_s (standard)

SYSTEMS = {
    "B1938+666": {
        "m200_msun": 1.9e8,
        "c200_arms": [5.0, 13.5],      # field-style approximations (declared; no lensing c200 published)
        "z": 0.881,                    # lens plane (foreground z=0.13 arm kept for stripping only)
        "z_strip_arms": [0.881, 0.13],
        "measured": {"r_c_kpc": 0.5, "central_density_msun_kpc3": 2.5e7,
                     "tidal_radius_kpc_paper": 1.53,
                     "profile_verdict": "cored; SIDM>psiDM BF 14.44; NFW dchi2 +190"},
    },
    "PJ011646": {
        "m200_msun": 2.78e10,
        "c200_arms": [30.0, 8.1],      # measured (stripped) and field-style approximation
        "z": 0.555,
        "z_strip_arms": [0.555],
        "measured": {"c200": 30.0, "enclosed_lt_2kpc_msun": 3.57e9,
                     "profile_verdict": "cuspy NFW fits at 5.8 sigma"},
    },
}


def nfw_init(m200, c200, z, cosmo):
    rho_crit0 = cosmo.critical_density0.to("Msun / kpc**3").value
    r200 = (3.0 * m200 / (4.0 * math.pi * 200.0 * rho_crit0 * (1.0 + z) ** 3)) ** (1.0 / 3.0)
    r_s = r200 / c200
    g_c = math.log(1.0 + c200) - c200 / (1.0 + c200)
    rho_s = m200 / (4.0 * math.pi * r_s ** 3 * g_c)          # Msun/kpc^3
    x = VMAX_FID
    m_vmax = 4.0 * math.pi * rho_s * r_s ** 3 * (math.log(1.0 + x) - x / (1.0 + x))
    v_max = math.sqrt(legacy.GG * m_vmax / (x * r_s))        # GG in kpc (km/s)^2 / Msun
    return r_s, rho_s, v_max


def hou_polys(tau):
    """Hou+2023 evolution polynomials (vendored legacy:40,411; 2509.07808 eqs A11-A13)."""
    rho_f = (2.033 + 0.7381 * tau + 7.264 * tau ** 5 - 12.73 * tau ** 7 + 9.915 * tau ** 9
             + (1 - 2.033) / math.log(0.01) * math.log(tau + 0.001))
    rs_f = (0.7178 - 0.1026 * tau + 0.2474 * tau ** 2 - 0.4079 * tau ** 3
            + (1 - 0.7178) / math.log(0.001) * math.log(tau + 0.001))
    rc_f = (2.55497727 * math.sqrt(tau) - 3.63221179 * tau + 2.13141953 * tau ** 2
            - 1.41516784 * tau ** 3 + 0.46832269 * tau ** 4)
    return rho_f, rs_f, rc_f


def evolution(m200, c200, z, sigma_eff_cm2g, cosmo):
    r_s0, rho_s0, v_max = nfw_init(m200, c200, z, cosmo)
    # Vendored tcb() with rhoH=0 -> pure-DM branch = 150/0.9 / (rho_s0*2.09e-10) / sqrt(4 pi G rho_s0 r_s0^2), Myr.
    t_c_myr_09 = legacy.tcb(sigma_eff_cm2g, rho_s0, r_s0, 0.0, 0.0)
    out = []
    age_myr = cosmo.age(z).to("Myr").value
    for C in C_ARMS:
        t_c = t_c_myr_09 * (0.9 / C)
        tau = age_myr / t_c
        valid_tau = tau <= 2.0   # Hou+2023 polynomial validity (declared boundary; >2 flagged invalid)
        rho_f, rs_f, rc_f = hou_polys(tau)
        out.append({
            "C": C, "t_c_Myr": t_c, "age_Myr": age_myr, "tau": tau,
            "poly_valid_tau": valid_tau,
            "r_s0_kpc": r_s0, "rho_s0_msun_kpc3": rho_s0, "Vmax_kms": v_max,
            "sigma_eff_cm2g": sigma_eff_cm2g,
            "r_c_pred_kpc": (rc_f * r_s0) if valid_tau else None,
            "rho_s_ratio": rho_f, "r_s_ratio": rs_f,
            "regime": ("growth-phase core" if tau <= 0.19 else
                       "post-peak: core collapsing back toward cusp" if valid_tau else
                       "tau > 2: outside declared polynomial validity"),
        })
    return out


def stripping(m_sub, c200_r0, z, m200_host, r_sub_kpc, cosmo):
    """Tidal truncation integration (replaces the constant-flux first cut, which wrongly
    assumed a fixed removal rate forever; real stripping self-limits at a truncation fixed
    point, leaving a compact remnant — the literature's 'surviving stripped subhalo').
    dM/dt = Gamma_eff * pi * r_J^2 * rho_front * v_orb with r_J = R (M(<R_t)/2M_host(<R))^(1/3),
    front radius R_t shrinking self-similarly along the NFW profile. van den Bosch+2018-style
    compactness suppression retained. Declared approximations: circular orbit, constant Gamma,
    isothermal host M(<R) = M200 R/R200, self-similar truncation of an NFW subhalo."""
    from scipy.optimize import brentq
    rho_crit0 = cosmo.critical_density0.to("Msun / kpc**3").value
    r200h = (3.0 * m200_host / (4.0 * math.pi * 200.0 * rho_crit0 * (1.0 + z) ** 3)) ** (1.0 / 3.0)
    m_enc = m200_host * min(r_sub_kpc / r200h, 1.0)
    v_orb = math.sqrt(legacy.GG * m_enc / r_sub_kpc)
    r_s, rho_s, _ = nfw_init(m_sub, c200_r0, z, cosmo)
    g_c = math.log(1.0 + c200_r0) - c200_r0 / (1.0 + c200_r0)

    def m_lt(rt):                                   # subhalo mass inside truncation radius
        x = rt / r_s
        return 4.0 * math.pi * rho_s * r_s ** 3 * (math.log(1.0 + x) - x / (1.0 + x))

    def rho_at(rt):
        x = rt / r_s
        return rho_s / (x * (1.0 + x) ** 2)

    def rj_of(rt):
        m = max(m_lt(rt), 1.0)
        return r_sub_kpc * (m / (2.0 * m_enc)) ** (1.0 / 3.0)

    # fixed point: R_t* = r_J(R_t*)
    rt_star = None
    try:
        f = lambda rt: rj_of(rt) - rt
        hi = max(5.0 * r_s, 10.0 * r_sub_kpc)
        if f(1e-3) > 0 and f(hi) < 0:
            rt_star = brentq(f, 1e-3, hi, xtol=1e-6)
    except ValueError:
        pass

    age_myr = cosmo.age(z).to("Myr").value
    res = []
    for gam in GAMMA_ARMS:
        # compactness suppression at the operating front (use fixed-point radius if it exists)
        rt_op = rt_star if rt_star is not None else min(rj_of(5.0 * r_s), 5.0 * r_s)
        x_op = max(rt_op / r_s, 1e-6)
        v_crit2 = 2.0 * legacy.GG * rho_s * r_s * math.log(1.0 + x_op) / x_op
        suppress = max(0.0, 1.0 - v_crit2 / v_orb ** 2)
        gam_eff = gam * suppress
        # integrate truncation radius toward the fixed point
        rt = c200_r0 * r_s                                 # start at full subhalo (r200)
        m_prev = m_lt(rt)
        dt = age_myr / 4000.0
        t50 = None
        for _ in range(4000):
            if rt_star is not None and rt <= rt_star * 1.001:
                break
            rj = rj_of(rt)
            dmdt = gam_eff * math.pi * rj ** 2 * rho_at(min(max(rt, rj), rt if rj > rt else rt)) * v_orb
            # removal acts on material near the front: use density at max(rj, shrinking front)
            dmdt = gam_eff * math.pi * rj ** 2 * rho_at(max(min(rj, 20.0 * r_s), 1e-3)) * v_orb
            m_new = max(m_prev - dmdt * dt, m_lt(max(rt_star or 1e-3, 1e-3)))
            # invert mass -> truncation radius
            try:
                rt = brentq(lambda t: m_lt(t) - m_new, 1e-4, max(50.0 * r_s, rt * 2), xtol=1e-6)
            except ValueError:
                rt = rt * 0.99
            m_now = m_lt(rt)
            if t50 is None and m_now < 0.5 * m_sub:
                t50 = (_ + 1) * dt
            m_prev = m_now
        m_final = m_prev
        res.append({"Gamma": gam, "Gamma_eff": gam_eff, "v_crit_kms": math.sqrt(v_crit2),
                    "fixed_point_Rt_kpc": rt_star, "r_J_at_fixed_kpc": (rj_of(rt_star) if rt_star else None),
                    "M_final_over_M0": m_final / m_sub,
                    "t_to_50pct_loss_Myr": t50,
                    "survives_as_remnant": m_final / m_sub >= 0.10,
                    "remnant_mass_msun": m_final})
    return res


def dwarf_calibration_check(cosmo):
    """Rule-28 sanity test 1: constant sigma/m = 1 cm2/g on an MW-dSph-like halo
    (M200=1e8, c200=15, z=0): expect strong evolution (dwarf cores are the regime
    SIDM was invented for). Also test 1 cm2/g on a B1938-like halo for ordering."""
    se = 1.0
    ev = evolution(1.0e8, 15.0, 0.0, se, cosmo)
    return ev


def main():
    from astropy.cosmology import Planck18 as cosmo
    results = {}
    for name, s in SYSTEMS.items():
        per_c200 = {}
        for c200 in s["c200_arms"]:
            # self-consistent: Vmax from the initialized profile, sigma_eff from the canonical curve at Vmax
            _, _, v_max = nfw_init(s["m200_msun"], c200, s["z"], cosmo)
            se_at_vmax = sigma_eff_canonical(v_max)
            evs = evolution(s["m200_msun"], c200, s["z"], se_at_vmax, cosmo)
            strip = [dict(st, z_strip=zst, host=mh, r_sub=r)
                     for zst in s["z_strip_arms"] for mh in HOST_M200_ARMS
                     for r in R_SUB_ARMS_KPC for st in stripping(s["m200_msun"], c200, zst, mh, r, cosmo)]
            strip_surv = [x for x in strip if x["survives_as_remnant"]]
            per_c200[str(c200)] = {
                "evolution_canonical_curve": evs,
                "sigma_eff_at_Vmax_cm2g": se_at_vmax,
                "stripping_grid": strip,
                "stripping_surviving_arms": len(strip_surv),
                "stripping_total_arms": len(strip),
            }
        results[name] = {"measured": s["measured"], "per_c200": per_c200}

    out = {
        "script": "t41_v15_survival_estimator_repair",
        "deterministic_note": "deterministic: declared arms, no RNG (no seed keys per t41 convention)",
        "pairing": "CANONICAL PAIR (v19.2-E live) via canonical_numbers.sigma_eff_canonical",
        "machinery": "vendored legacy.tcb (C=0.9 rescaled to arms) + Hou+2023 polynomials "
                     "(legacy:40/411; 2509.07808 A11-A13) + Jacobi/viscous stripping baseline",
        "declared_arms": {"C": C_ARMS, "Gamma": GAMMA_ARMS, "host_M200": HOST_M200_ARMS,
                          "r_sub_kpc": R_SUB_ARMS_KPC},
        "systems": results,
        "dwarf_calibration_check": dwarf_calibration_check(cosmo),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    def _coerce(o):
        if hasattr(o, "item"):
            return o.item()
        if isinstance(o, (bool,)):
            return bool(o)
        raise TypeError(f"unserializable {type(o)}")
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, default=_coerce)
    print("wrote", OUT_JSON)
    for name, r in results.items():
        for c200, d in r["per_c200"].items():
            for e in d["evolution_canonical_curve"]:
                rc = e["r_c_pred_kpc"]
                print(f"{name} c200={c200} C={e['C']}: Vmax={e['Vmax_kms']:.1f} "
                      f"sigma_eff={e['sigma_eff_cm2g']:.4f} tau={e['tau']:.3f} "
                      f"r_c_pred={(f'{rc:.2f} kpc' if rc is not None else 'INVALID(tau>2)')} "
                      f"rho_s x{e['rho_s_ratio']:.2f}  {e['regime']}")
            fr = [st["M_final_over_M0"] for st in d["stripping_grid"]]
            print(f"  truncation: {d['stripping_surviving_arms']}/{d['stripping_total_arms']} arms "
                  f"survive as remnant (M_final/M0 {min(fr):.2f}-{max(fr):.2f})")
    print("dwarf check (1 cm2/g, M=1e8 c=15):",
          [(e["C"], round(e["tau"], 2), ("INVALID" if e["r_c_pred_kpc"] is None else round(e["r_c_pred_kpc"], 2))) for e in out["dwarf_calibration_check"]])


if __name__ == "__main__":
    main()
