# t41_v18_high_v_band_referee3.py — record-only: referee #3 (SDSS J0946+1006) and the
# >40 km/s band tension test, run through the t41_v15 repaired survival machinery.
# PAIRING: CANONICAL PAIR. Canonical curve ONLY through canonical_numbers.sigma_eff_canonical
# (via t41_v15's evolution()). Sensitivity arms multiply the canonical *output* by declared
# factors — they are not a new curve and introduce no new model parameters.
#
# Why: the canonical curve (registry 7.20) is calibrated at low velocity (v_target = 28.47 km/s
# band from the dwarf/LSB channels). Referee #3 (arXiv:2411.08565 O'Riordan+2024: bound subhalo,
# v_max = 87.85 +16.86/-9.81 km/s, r_max = 0.28 +0.27/-0.16 kpc, M200 ~ 5.2e9 Msun,
# c200 ~ 350, 4-sigma Lambda-CDM concentration outlier, log alpha_Bayes ~ 7 after Despali prior)
# and PJ011646 (Vmax ~ 90 km/s) both sit >40 km/s above the calibration band. This script
# measures what the canonical curve *extrapolates* there and whether that extrapolation can
# produce the observed gravothermal signature at all — the record-only tension test.
#
# Profile consistency (rule-28 checks 1&3): compare nfw_init Vmax and r_max=1.75 r_s against
# the published measured v_max / r_max for each declared c200 arm. Deterministic (declared; no
# seed keys). Not wired into the ladder.

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import t41_v15_survival_estimator_repair as base   # repaired machinery (Hou polynomials, tcb, truncation)
from canonical_numbers import sigma_eff_canonical

OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v18_high_v_band_referee3.json"

# Declared arms
SE_BANDS = [1.0, 5.0, 20.0]          # sensitivity multipliers on canonical sigma_eff(Vmax)
C200_ARMS_J0946 = [350.0, 50.0]      # published NFW best-fit (c=10^2.55) and field-style low-c arm
HOST_ARMS_J0946 = [1.0e13, 3.0e13]   # lens group mass regime for J0946 (group, not cluster)
R_SUB_ARMS_J0946_KPC = [4.0, 15.0, 40.0]

SYSTEMS = {
    "SDSSJ0946+1006": {
        "m200_msun": 5.2e9,
        "c200_arms": C200_ARMS_J0946,
        "z": 0.207,                       # measured subhalo redshift (bound: < z_lens 0.222)
        "z_strip_arms": [0.207],
        "host_arms": HOST_ARMS_J0946,
        "r_sub_arms": R_SUB_ARMS_J0946_KPC,
        "measured": {"v_max_kms": 87.85, "v_max_err": [9.81, 16.86],
                     "r_max_kpc": 0.28, "r_max_err": [0.16, 0.27],
                     "log10_c200": 2.55, "c200_err": [0.25, 0.31],
                     "profile_verdict": "overconcentrated NFW / gravothermal candidate; "
                                        "log alpha_Bayes ~7 for SIDM after Despali prior"},
    },
    "PJ011646_highv": {
        "m200_msun": 2.78e10,
        "c200_arms": [30.0],
        "z": 0.555,
        "z_strip_arms": [0.555],
        "host_arms": [1.0e13, 3.0e13],
        "r_sub_arms": [4.0, 15.0, 40.0],
        "measured": {"c200": 30.0,
                     "profile_verdict": "cuspy NFW fits at 5.8 sigma"},
    },
}


def main():
    from astropy.cosmology import Planck18 as cosmo
    results = {}
    for name, s in SYSTEMS.items():
        per = {}
        for c200 in s["c200_arms"]:
            r_s0, rho_s0, v_max = base.nfw_init(s["m200_msun"], c200, s["z"], cosmo)
            r_max_pred = 1.75 * r_s0
            se0 = sigma_eff_canonical(v_max)
            entry = {"Vmax_pred_kms": v_max, "r_max_pred_kpc": r_max_pred,
                     "sigma_eff_canonical_at_Vmax": se0, "evolutions": []}
            meas = s["measured"]
            if "v_max_kms" in meas:
                lo = meas["v_max_kms"] - meas["v_max_err"][0]
                hi = meas["v_max_kms"] + meas["v_max_err"][1]
                entry["Vmax_measured_range_kms"] = [lo, hi]
                entry["Vmax_pred_inside_measured_range"] = bool(lo <= v_max <= hi)
            if "r_max_kpc" in meas:
                lo = meas["r_max_kpc"] - meas["r_max_err"][0]
                hi = meas["r_max_kpc"] + meas["r_max_err"][1]
                entry["r_max_measured_range_kpc"] = [lo, hi]
                entry["r_max_pred_inside_measured_range"] = bool(lo <= r_max_pred <= hi)
            for band in SE_BANDS:
                se = se0 * band
                evs = base.evolution(s["m200_msun"], c200, s["z"], se, cosmo)
                entry["evolutions"].append({"se_band": band, "sigma_eff_cm2g": se, "arms": evs})
            strip = [dict(st, z_strip=zst, host=mh, r_sub=r)
                     for zst in s["z_strip_arms"] for mh in s["host_arms"]
                     for r in s["r_sub_arms"] for st in base.stripping(s["m200_msun"], c200, zst, mh, r, cosmo)]
            entry["stripping_grid"] = strip
            entry["stripping_surviving_arms"] = sum(1 for x in strip if x["survives_as_remnant"])
            entry["stripping_total_arms"] = len(strip)
            per[str(c200)] = entry
        results[name] = per

    # tension summary
    summary = {}
    for name, per in results.items():
        taus = [a["tau"] for c in per.values() for e in c["evolutions"] for a in e["arms"]]
        valid = [a["tau"] for c in per.values() for e in c["evolutions"] for a in e["arms"] if a["poly_valid_tau"]]
        summary[name] = {
            "tau_min": min(taus), "tau_max": max(taus),
            "n_arms_valid_tau": len(valid), "n_arms_total": len(taus),
            "Vmax_pred_kms_by_c200": {c: per[c]["Vmax_pred_kms"] for c in per},
        }
    out = {"summary": summary, "results": results,
           "notes": [
               "record-only tension test; canonical curve extrapolated above its 28 km/s calibration band",
               "SE_BANDS are declared sensitivity multipliers on canonical output, not a new curve",
               "poly_valid_tau boundary tau<=2 enforced exactly as in t41_v15",
           ]}
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        import numpy as np
        def _d(o):
            if isinstance(o, (np.bool_,)):
                return bool(o)
            if isinstance(o, (np.integer,)):
                return int(o)
            if isinstance(o, (np.floating,)):
                return float(o)
            raise TypeError(o)
        json.dump(out, f, indent=2, default=_d)
    print(json.dumps(summary, indent=2))
    # print profile-consistency lines
    for name, per in results.items():
        for c, e in per.items():
            print(name, "c200=%s Vmax_pred=%.1f r_max_pred=%.2f" % (
                c, e["Vmax_pred_kms"], e["r_max_pred_kpc"]),
                {k: v for k, v in e.items() if "inside" in k})
    print("wrote:", OUT_JSON)


if __name__ == "__main__":
    main()
