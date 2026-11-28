# t41_v14_individual_subhalo_referee.py — record-only pilot: the two individually
# MEASURED strong-lensing subhalos as referee data for the canonical model.
# PAIRING: CANONICAL PAIR. Binds the live canonical curve ONLY through
# canonical_numbers.sigma_eff_canonical (registry 7.20); amplitude constants are
# referenced by name only (registry-classifier convention, as in t41_v12/v13).
#
# Referee systems (read from the papers directly, 2026-11-29):
#   B1938+666  arXiv:2509.07808 (ApJL 991, L27): subhalo M = 1.9e8 +/- 0.1e8 Msun,
#              lens-plane z = 0.881 (foreground alternatives z=0.13+/-0.07 and z=1.42
#              remain open in the literature); non-parametric reconstruction finds a
#              core rc ~ 0.5 kpc, rho_c ~ 2.5e7 Msun/kpc^3; model comparison:
#              NFW worse than psiDM by dchi2 = +190.4, SIDM better than psiDM
#              (dchi2 = -2.67; Bayes factor SIDM/psiDM = 14.44). Their SIDM model is
#              the Yang/Hou parametric family -- the same upstream this repo vendors.
#   PJ011646   arXiv:2605.21212 (ALMA dust continuum): subhalo M200 = 2.78e10
#              (+0.43/-0.66)e10 Msun, c200 = 30 (+5/-7), lens z = 0.555, source z = 2.125,
#              detected at 5.8 sigma relative to an EPL+multipole macromodel; enclosed
#              projected mass M(<2 kpc) = 3.57e9 +/- 0.15e9 Msun; 3-sigma sensitivity
#              floor M200 ~ 8e8 Msun. NFW (cuspy) fits well.
#
# Machinery: identical to t41_v13 (registry 7.23): internal reading uses the
# Bareyrolis+2000 Vmax(M) relation; survival s = exp(-t_age/t_evap) with the project
# Channel-24 evaporation form t_evap = 1/(sigma_eff * rho_host * v); isothermal
# host M(<r) = M200 * r/r200 (declared crudeness: extrapolates the host profile to
# sub-kpc radii -- see verdict_notes). Orbital reading reported alongside for parity.
#
# Record-only. Zero new model parameters. NOT wired into the likelihood ladder.
# Deterministic analytic evaluation; no RNG (no seed key per the t41 convention).

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from canonical_numbers import sigma_eff_canonical, V_TARGET_KMS
from t41_v13_eclipse_subhalo_forecast import (
    VMAX_REF_KMS, VMAX_REF_M, G_KPC, MSUN_KG, KPC_M,
)

OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v14_individual_subhalo_referee.json"

# Sensitivity arms (declared): host halo mass and subhalo projected radius.
HOST_M200_ARMS = [1.0e12, 1.0e13, 1.0e14]
R_SUB_ARMS_KPC = [0.3, 0.7, 1.5]
BOOST = 1.0  # canonical amplitude only

SYSTEMS = {
    "B1938+666": {
        "citation": "arXiv:2509.07808 (ApJL 991, L27), subhalo from Vegetti+2013 / Lagattuta+2017",
        "m_sub_msun": 1.9e8,
        "m_sub_err": [1.8e8, 2.0e8],
        "z_arms": [0.13, 0.881],  # foreground alternative and lens-plane assumption
        "measured": {
            "core_radius_kpc": 0.5,
            "central_density_msun_kpc3": 2.5e7,
            "dchi2_nfw_vs_psidm": 190.4,
            "dchi2_sidm_vs_psidm": -2.67,
            "bayes_factor_sidm_over_psidm": 14.44,
            "inner_slope_gnfw_limit": "gamma < 1.6 (gNFW, Vegetti/Lagattuta); conflicting steeper estimates in literature",
        },
    },
    "PJ011646": {
        "citation": "arXiv:2605.21212 (Amvrosiadis+ 2026, ALMA)",
        "m_sub_msun": 2.78e10,
        "m_sub_err": [2.12e10, 3.21e10],
        "z_arms": [0.555],  # lens plane (paper assumes subhalo at lens redshift)
        "measured": {
            "c200": 30.0,
            "detection_sigma": 5.8,
            "enclosed_mass_lt_2kpc_msun": 3.57e9,
            "sensitivity_floor_m200_msun": 8e8,
            "profile_favored": "cuspy NFW (c200=30 consistent with stripped NFW)",
        },
    },
}


def survival(m_sub, z_sub, m200_host, r_sub_kpc, reading):
    """Replicates the t41_v13 survival evaluation for a single subhalo."""
    from astropy.cosmology import Planck18 as cosmo
    rho_crit0 = cosmo.critical_density0.to("Msun / kpc**3").value
    r200 = (3.0 * m200_host / (4.0 * math.pi * 200.0 * rho_crit0 * (1.0 + z_sub) ** 3)) ** (1.0 / 3.0)
    m_enc = m200_host * min(r_sub_kpc / r200, 1.0)            # isothermal M(<r) (declared crudeness)
    rho_host = m_enc / (4.0 / 3.0 * math.pi * r_sub_kpc ** 3)  # mean host density within r_sub
    rho_host_si = rho_host * MSUN_KG / KPC_M ** 3
    v_orb = math.sqrt(G_KPC * m_enc / r_sub_kpc)
    v_int = VMAX_REF_KMS * (m_sub / VMAX_REF_M) ** (1.0 / 3.0)
    v = v_orb if reading == "orbital" else v_int
    se = sigma_eff_canonical(v) * BOOST
    t_age_s = cosmo.age(z_sub).to("s").value
    if se <= 0:
        s, t_evap_s = 1.0, float("inf")
    else:
        t_evap_s = 1.0 / ((se * 0.1) * rho_host_si * (v * 1000.0))  # Channel-24 form, as in t41_v13
        s = 1.0 if t_evap_s > 50 * t_age_s else math.exp(-min(t_age_s / t_evap_s, 700.0))
    return {
        "z_sub": z_sub, "host_M200": m200_host, "r_sub_kpc": r_sub_kpc, "reading": reading,
        "v_kms": v, "sigma_eff_cm2g": se, "host_density_msun_kpc3": rho_host,
        "t_evap_yr": (t_evap_s / 3.15576e7) if math.isfinite(t_evap_s) else None,
        "survival": s,
    }


def main():
    results = {}
    for name, sysinfo in SYSTEMS.items():
        grid = []
        for z_sub in sysinfo["z_arms"]:
            for mh in HOST_M200_ARMS:
                for r in R_SUB_ARMS_KPC:
                    for reading in ("internal", "orbital"):
                        grid.append(survival(sysinfo["m_sub_msun"], z_sub, mh, r, reading))
        se_int = sigma_eff_canonical(VMAX_REF_KMS * (sysinfo["m_sub_msun"] / VMAX_REF_M) ** (1 / 3.0))
        results[name] = {
            "measured": sysinfo["measured"],
            "citation": sysinfo["citation"],
            "internal_Vmax_kms": VMAX_REF_KMS * (sysinfo["m_sub_msun"] / VMAX_REF_M) ** (1 / 3.0),
            "sigma_eff_at_internal_Vmax_cm2g": se_int,
            "grid": grid,
            "survival_summary_internal": {
                "min": min(g["survival"] for g in grid if g["reading"] == "internal"),
                "max": max(g["survival"] for g in grid if g["reading"] == "internal"),
            },
        }

    out = {
        "script": "t41_v14_individual_subhalo_referee",
        "deterministic_note": "deterministic: analytic single-halo evaluation over declared arms, "
                              "no RNG (no seed key per the deterministic t41 scan-family convention)",
        "pairing": "CANONICAL PAIR (v19.2-E live) via canonical_numbers.sigma_eff_canonical",
        "machinery": "identical Channel-24 survival form as t41_v13 (registry 7.23); "
                     "internal reading = Vmax(M) (Bareyrolis+2000), orbital reading reported alongside",
        "v_target_kms": V_TARGET_KMS,
        "declared_arms": {"host_M200_msun": HOST_M200_ARMS, "r_sub_kpc": R_SUB_ARMS_KPC, "boost": BOOST},
        "systems": results,
        "verdict_notes": [
            "Core physics face (B1938+666): an independent team's non-parametric reconstruction of a "
            "1.9e8 Msun subhalo finds a kpc-scale core and prefers SIDM over CDM (NFW disfavored by "
            "dchi2 ~ 190); the canonical internal-velocity sigma_eff at this mass sits on the "
            "resonance plateau, i.e. the model predicts a cored subhalo -- consistent with the measurement.",
            "Survival face (both systems): under the Channel-24 form at canonical amplitude, subhalos "
            "held at sub-kpc radii in galaxy-mass hosts evaporate on << age-of-universe timescales "
            "across all declared arms -- the two real detections (1.9e8 at B1938, 2.78e10 at PJ011646, "
            "5.8 sigma) sit in tension with the crude lens-plane survival estimate.",
            "Escape routes, all declared, none adjudicated: (1) the Channel-24 form ignores subhalo "
            "self-binding (mass enters only through sigma_eff(v)); (2) isothermal host extrapolation to "
            "sub-kpc radii overstates rho_host; (3) B1938 subhalo redshift is open (z=0.13 foreground "
            "line-of-sight candidate removes the dense-host environment entirely); (4) PJ011646 host "
            "mass is unmodelled in the paper.",
            "This pilot is record-only: it identifies where the model must be sharpened before any "
            "likelihood wiring (n_params-vs-n_channels gate: these two systems would be genuine new "
            "independent channels, but the survival estimator must be fixed first).",
        ],
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print(f"wrote {OUT_JSON}")
    for name, r in results.items():
        print(f"{name}: Vmax_int={r['internal_Vmax_kms']:.1f} km/s, "
              f"sigma_eff={r['sigma_eff_at_internal_Vmax_cm2g']:.3f} cm2/g, "
              f"survival_internal range [{r['survival_summary_internal']['min']:.2e}, "
              f"{r['survival_summary_internal']['max']:.3f}] over {len(r['grid'])} arms")


if __name__ == "__main__":
    main()
