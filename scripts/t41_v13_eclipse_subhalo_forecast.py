# -*- coding: utf-8 -*-
# PAIRING: CANONICAL PAIR. This module binds the live canonical pairing (v19.2-E live pair,
# f_H = 0.7501856 with sigma_0 = 0.0041536, sigma_peak = 317.4846, sigma_1 = 1.2,
# v_target = 28.47, a_slope = 1.198) via canonical_numbers.sigma_eff_canonical (registry 7.20).
"""t41_v13 — Channel-24-style subhalo forecast on the REAL ECLIPSE 7,980-lens census.

Record-only forecast; NOT wired into the ladder, channels.json, or any paper claim
(n_params-vs-n_channels gate: zero new model parameters; all census assumptions are
declared arms, not fits). Builds on t41_v12 (registry 7.21).

What is REAL data here (all from the released ECLIPSE-C model tables + ECLIPSE-D):
  - per-lens effective Einstein radius theta_E (7,980 SC systems)
  - per-lens lens photometric redshift and stellar mass (ECLIPSE-D key table)

What is a declared CENSUS MODEL (the LensPop-style observable construction):
  - detection floor   M_det = 0.01 x M(<theta_E)   (1% Sigma_cr anomaly sensitivity,
                      the project's Channel-24 sensitivity convention)
  - host halo mass    log10 M200 = log10 M* + D_host, arms {1.2, 1.4, 1.6}
                      (abundance-matching band around the Moster+2013 / Behroozi+2013
                      stellar-to-halo relation at logM* ~ 11.4; central 1.4)
  - host profile      isothermal within R200: M(<r) = M200 r/R200; mean density inside r
                      (declared simplification vs NFW concentration)
  - subhalo population dN/dM = A M^-2 in [1e6, 0.1 M(<R_E)] Msun with
                      A = f_sub M(<R_E) / ln(Mhi/Mlo), f_sub = 0.10 declared
                      (Van den Bosch / LensPop-style flat-in-lnM subhalo census)

SIDM survival (the project's own Channel-24 evaporation form, t_evap ~ (sigma_eff v rho_host)^-1):
  reading ORBITAL : v = circular velocity of the host at r = R_E/2  (~150-400 km/s group scale)
  reading INTERNAL: v = Vmax(M) of the subhalo, Vmax = 33.1 (M/1e10 Msun)^(1/3) km/s
                    (Bareyrolis+2000 relation) -- this is where the live canonical curve's
                    28.47 km/s resonance lands (M ~ 6e9 Msun)
  survival S(M) = exp(-t_age(z_l) / t_evap); arms: canonical 1x, boost 10x, boost 100x.

Deterministic: analytic bins, no RNG (no seed key, per the deterministic t41 scan-family
convention). Output: v0.3-prelim/data/results/t41_v13_eclipse_subhalo_forecast.json
"""
import csv
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
import sys
if str(REPO / "scripts") not in sys.path:
    sys.path.insert(0, str(REPO / "scripts"))

from canonical_numbers import sigma_eff_canonical, V_TARGET_KMS  # canonical pair (see header)

ECL = REPO / "data" / "reference" / "eclipse"
MASTER = ECL / "ECLIPSE_lens_models/csv_release/dr1_catalogue_v5_full/csv/dr1_catalogue_15072_master.csv"
ECLD_KEY = ECL / "eclipse_dr1_catalogue_key_v20261103.csv"
OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v13_eclipse_subhalo_forecast.json"

Z_SOURCE_ARMS = [1.0, 1.5, 2.0]
D_HOST_ARMS = [1.2, 1.4, 1.6]           # log10(M200/Mstar) abundance-matching band
D_HOST_CENTRAL = 1.4
F_SUB = 0.10                            # declared subhalo mass fraction
M_LO = 1.0e6                            # Msun subhalo lower cutoff (declared)
N_BINS = 80                             # log bins for the subhalo census
BOOSTS = [1.0, 10.0, 100.0]
VMAX_REF_KMS = 33.1                     # Bareyrolis+2000 Vmax at 1e10 Msun
VMAX_REF_M = 1.0e10
G_KPC = 4.302e-6                        # kpc (km/s)^2 / Msun
MSUN_KG = 1.98847e30
KPC_M = 3.0856775815e19
ARCSEC_RAD = math.pi / 180.0 / 3600.0


def fnum(row, key):
    v = row.get(key, "")
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def pct(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100.0
    lo, hi = math.floor(k), math.ceil(k)
    if lo == hi:
        return xs[int(k)]
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def dist(xs):
    xs = [x for x in xs if x is not None and math.isfinite(x)]
    if not xs:
        return {"n": 0}
    return {"n": len(xs), "median": pct(xs, 50), "p16": pct(xs, 16), "p84": pct(xs, 84),
            "p1": pct(xs, 1), "p99": pct(xs, 99)}


def main():
    from astropy.cosmology import Planck18 as cosmo

    # ------------------------------------------------------------------ inputs
    with open(MASTER, newline="", encoding="utf-8") as f:
        master = list(csv.DictReader(f))
    sc = [r for r in master if (r.get("inspection_consensus_75") or "").strip() == "Success"]
    ecl_d = {}
    with open(ECLD_KEY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            uid = (r.get("unique_identifier") or "").strip()
            if uid:
                ecl_d[uid] = r

    rho_crit0 = cosmo.critical_density0.to("Msun / kpc**3").value   # ~1.3e11

    # resonance mass where the live canonical internal velocity equals V_TARGET
    m_res = VMAX_REF_M * (V_TARGET_KMS / VMAX_REF_KMS) ** 3

    totals = {}      # (zs, boost, reading) -> accumulated counts
    m_det_by_arm = {str(zs): [] for zs in Z_SOURCE_ARMS}
    lenses_with_res_in_range = {str(zs): 0 for zs in Z_SOURCE_ARMS}
    n_used = {str(zs): 0 for zs in Z_SOURCE_ARMS}
    n_lenses_total = 0

    for r in sc:
        uid = (r.get("unique_identifier") or "").strip()
        th = fnum(r, "mass_effective_einstein_radius")
        d = ecl_d.get(uid, {})
        z_l = fnum(d, "eclipse_median_phz")
        log_mstar = fnum(d, "eclipse_log_survived_mass_med")
        if th is None or th <= 0 or z_l is None or not (0.05 <= z_l <= 3.0) \
                or log_mstar is None or log_mstar <= 0:
            continue
        n_lenses_total += 1
        for zs in Z_SOURCE_ARMS:
            if zs <= z_l + 0.05:
                continue
            dl = cosmo.angular_diameter_distance(z_l).to("m").value
            ds = cosmo.angular_diameter_distance(zs).to("m").value
            dls = cosmo.angular_diameter_distance(zs - z_l).to("m").value
            r_e_kpc = th * ARCSEC_RAD * dl / KPC_M
            sigma_cr = (2.99792458e8 ** 2 / (4 * math.pi * 6.67430e-11)) * ds / (dl * dls)  # kg/m^2
            m_enc = math.pi * (r_e_kpc * KPC_M) ** 2 * sigma_cr / MSUN_KG                   # Msun
            m_det = 0.01 * m_enc
            m_det_by_arm[str(zs)].append(m_det)
            n_used[str(zs)] += 1

            for d_host in D_HOST_ARMS:
                key_suffix = (zs, d_host)
                m200 = 10 ** (log_mstar + d_host)
                r200 = (3.0 * m200 / (4 * math.pi * 200.0 * rho_crit0 * (1 + z_l) ** 3)) ** (1 / 3.0)
                m_r = m200 * min(r_e_kpc / r200, 1.0)          # isothermal M(<r)
                if m_r <= M_LO:
                    continue
                m_hi = 0.1 * m_r
                r_half = r_e_kpc / 2.0
                m_rhalf = m200 * min(r_half / r200, 1.0)
                rho_host = m_rhalf / (4.0 / 3.0 * math.pi * r_half ** 3)      # Msun/kpc^3
                rho_host_si = rho_host * MSUN_KG / KPC_M ** 3                # kg/m^3
                v_orb = math.sqrt(G_KPC * m_rhalf / r_half)                   # km/s
                t_age_s = cosmo.age(z_l).to("s").value
                a_coef = F_SUB * m_r / math.log(m_hi / M_LO)                  # dN/dM = a M^-2

                if m_hi <= M_LO:
                    continue
                if M_LO <= m_res <= m_hi:
                    lenses_with_res_in_range[str(zs)] += 1

                log_m = [math.log10(M_LO) + (math.log10(m_hi) - math.log10(M_LO)) * i / (N_BINS - 1)
                         for i in range(N_BINS)]
                for boost in BOOSTS:
                    n_cdm_det = a_coef * (1.0 / m_det - 1.0 / m_hi)          # dN/dM integrated > m_det
                    for reading in ("orbital", "internal"):
                        n_sidm = 0.0
                        for lm in log_m:
                            m = 10 ** lm
                            if m < m_det:
                                continue
                            dm_bin = m * (math.log(10) * (math.log10(m_hi) - math.log10(M_LO)) / (N_BINS - 1))
                            count = a_coef * dm_bin / m ** 2
                            v = v_orb if reading == "orbital" else VMAX_REF_KMS * (m / VMAX_REF_M) ** (1 / 3.0)
                            se = sigma_eff_canonical(v) * boost
                            if se <= 0:
                                n_sidm += count
                                continue
                            # t_evap = 1/(sigma_eff[cm2/g->m2/kg] * rho * v)  (project Channel-24 form)
                            t_evap = 1.0 / ((se * 0.1) * rho_host_si * (v * 1000.0))
                            s = 1.0 if t_evap > 50 * t_age_s else math.exp(-min(t_age_s / t_evap, 700.0))
                            n_sidm += count * s
                        key = (str(zs), str(d_host), str(boost), reading)
                        cur = totals.setdefault(key, {"cdm": 0.0, "sidm": 0.0, "n": 0})
                        cur["cdm"] += max(n_cdm_det, 0.0)
                        cur["sidm"] += n_sidm
                        cur["n"] += 1

    forecast = {
        "script": "t41_v13_eclipse_subhalo_forecast",
        "deterministic_note": "deterministic: analytic binned census, no RNG (no seed key per the "
                              "deterministic t41 scan-family convention)",
        "pairing": "CANONICAL PAIR (v19.2-E live) via canonical_numbers.sigma_eff_canonical",
        "n_lenses_sc_usable": n_lenses_total,
        "n_lenses_used_per_zs": n_used,
        "m_det_msun": {zs: dist(v) for zs, v in m_det_by_arm.items()},
        "resonance_mass_msun": m_res,
        "n_lenses_with_resonance_band_inside_sensitivity": lenses_with_res_in_range,
        "sigma_eff_canonical_reference_cm2g": {
            str(v): sigma_eff_canonical(v) for v in (50, 100, 150, 200, 300, 400, 550, 750)},
        "expected_detectable_subhalos_total": {
            f"z_s={k[0]}|D_host={k[1]}|boost={k[2]}x|v={k[3]}":
                {"n_lenses": v["n"],
                 "N_CDM": round(v["cdm"], 1),
                 "N_SIDM": round(v["sidm"], 1),
                 "ratio": round(v["sidm"] / v["cdm"], 4) if v["cdm"] > 0 else None}
            for k, v in sorted(totals.items())},
    }
    # keep only the central host arm + report arm spread summary to bound output size
    central = {k: v for k, v in forecast["expected_detectable_subhalos_total"].items()
               if k.endswith(("boost=1.0x|v=orbital", "boost=1.0x|v=internal",
                              "boost=10.0x|v=internal", "boost=100.0x|v=internal"))
               and f"D_host={D_HOST_CENTRAL}" in k}
    arms_all = forecast["expected_detectable_subhalos_total"]
    ratio_min = min((v["ratio"] for v in arms_all.values() if v["ratio"] is not None), default=None)
    ratio_max = max((v["ratio"] for v in arms_all.values() if v["ratio"] is not None), default=None)
    forecast["expected_detectable_subhalos_central_D_host"] = central
    forecast["ratio_sidm_to_cdm_across_all_arms"] = {"min": ratio_min, "max": ratio_max}
    forecast["limits_declared"] = [
        "record-only forecast: not wired into the ladder; zero new model parameters",
        "M_det = 1% M(<theta_E) is a sensitivity ASSUMPTION (LensPop convention), not a measurement",
        "host halo mass is an abundance-matching proxy arm, not measured per lens",
        "isothermal mean-density host simplifies away NFW concentration (boosts t_evap by 2-4x at r<R_E)",
        "subhalo population is a flat-in-lnM scaling, not an N-body realization; absolute counts carry",
        "  factor-of-few uncertainty, ratios are more robust",
        "per-system source redshifts not released: z_s arms 1.0/1.5/2.0",
        "internal-velocity reading applies Vmax(M) to subhalos near the Einstein radius; tidal effects",
        "  (stripping, disk shocking) are not modelled and would deepen suppression in the resonance band",
        "boost arms 10x/100x are sensitivity scans, NOT model amplitudes (canonical arm is 1x)",
    ]
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(forecast, indent=2, default=float), encoding="utf-8")
    print(json.dumps({k: forecast[k] for k in
                      ["n_lenses_sc_usable", "n_lenses_used_per_zs", "resonance_mass_msun",
                       "n_lenses_with_resonance_band_inside_sensitivity",
                       "expected_detectable_subhalos_central_D_host",
                       "ratio_sidm_to_cdm_across_all_arms"]}, indent=1)[:3200])
    print("wrote", OUT_JSON)


if __name__ == "__main__":
    main()
