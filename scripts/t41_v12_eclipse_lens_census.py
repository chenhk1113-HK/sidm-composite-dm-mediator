#!/usr/bin/env python3
"""t41_v12 — Euclid ECLIPSE real-sample lens census (record-only).

Consumes the locally downloaded ECLIPSE DR1 releases (see registry section 7.21):
  - ECLIPSE object catalogue  (26,662 objects, grades, DESI spec-z column)
  - ECLIPSE-C model snapshot  dr1_catalogue_v5_full/csv/ (15,072 modelled rows)
  - ECLIPSE-D lens photometry (lens photo-z, stellar mass, consensus labels)

Purpose (observable base for a future Channel-24/25-style subhalo forecast on
REAL Euclid data, per owner decision 2026-11-28 "1. do it"):
  1. Reproduce / cross-check the paper's headline counts from the released tables.
  2. Einstein-radius, magnification, lens-z, stellar-mass distributions of the
     successfully-modelled (SC) sample.
  3. Physical Einstein radii and enclosed mass M(<theta_E) = pi R_E^2 Sigma_cr
     (exact for the released SIE model) under declared z_source arms -- the
     per-system source redshift is NOT in the released CSVs (gap declared).

NO SIDM curve, NO sigma amplitude, NO model parameters enter this script.
Record-only: writes a JSON census; does not touch the ladder, channels, or
frozen numbers. Deterministic (no RNG; seed: none).
"""
import csv
import json
import math
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ECL = REPO / "data" / "reference" / "eclipse"
MASTER = ECL / "ECLIPSE_lens_models/csv_release/dr1_catalogue_v5_full/csv/dr1_catalogue_15072_master.csv"
PHOTOMETRY = ECL / "ECLIPSE_lens_models/csv_release/dr1_catalogue_v5_full/csv/photometry.csv"
OBJCAT = ECL / "ECLIPSE_object_catalogue/ECLIPSE_object_catalogue.csv"
ECLD_KEY = ECL / "eclipse_dr1_catalogue_key_v20261103.csv"
OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "t41_v12_eclipse_census.json"

# Declared arms for the (unreleased) per-system source redshift.
# ECLIPSE-A body: source redshifts 0.3-2.7; lens z median 0.68.
Z_SOURCE_ARMS = [1.0, 1.5, 2.0]

C_LIGHT = 2.99792458e8          # m/s
G_NEWTON = 6.67430e-11          # m^3/kg/s^2
MSUN = 1.98847e30               # kg
MPC_M = 3.0856775815e22         # m
ARCSEC_RAD = math.pi / 180.0 / 3600.0


def pct(xs, p):
    """Simple percentile (linear interpolation), p in [0,100]."""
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
    return {
        "n": len(xs),
        "median": round(pct(xs, 50), 4),
        "p16": round(pct(xs, 16), 4),
        "p84": round(pct(xs, 84), 4),
        "p1": round(pct(xs, 1), 4),
        "p99": round(pct(xs, 99), 4),
    }


def fnum(row, key):
    v = row.get(key, "")
    if v is None or v == "":
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def sigma_cr(z_l, z_s, cosmo):
    """Critical surface density kg/m^2 (standard lensing definition)."""
    dl = cosmo.angular_diameter_distance(z_l).to("m").value
    ds = cosmo.angular_diameter_distance(z_s).to("m").value
    dls = cosmo.angular_diameter_distance(z_s - z_l).to("m").value if z_s > z_l else float("nan")
    if not math.isfinite(dls) or dls <= 0:
        return None
    return (C_LIGHT ** 2 / (4 * math.pi * G_NEWTON)) * (ds / (dl * dls))


def main():
    from astropy.cosmology import Planck18 as cosmo

    out = {"script": "t41_v12_eclipse_lens_census",
           "deterministic_note": "deterministic: pure table statistics, no RNG (no seed key per the "
                                 "deterministic t41 scan-family convention)",
           "snapshot": "dr1_catalogue_v5_full (cutoff 2026-10-29T13:31:28Z)",
           "cosmology": "Planck18 (astropy)"}

    # ---------------------------------------------------------------- master
    with open(MASTER, newline="", encoding="utf-8") as f:
        master = list(csv.DictReader(f))
    grade_counts = {}
    consensus_counts = {}
    sc_rows = []
    for r in master:
        g = (r.get("grade") or "").strip()
        grade_counts[g] = grade_counts.get(g, 0) + 1
        cons = (r.get("inspection_consensus_75") or "").strip()
        consensus_counts[cons] = consensus_counts.get(cons, 0) + 1
        if cons == "Success":  # 'Success' == the paper's "SC" label (counts match exactly)
            sc_rows.append(r)
    out["master_rows"] = len(master)
    out["grade_counts_master"] = grade_counts
    out["inspection_consensus75_counts"] = consensus_counts
    out["paper_comparison_counts"] = {
        "master_rows_vs_paper_AB": [len(master), 15072],
        "gradeA_master_vs_paper": [grade_counts.get("A"), 6073],
        "gradeB_master_vs_paper": [grade_counts.get("B"), 8999],
        "sc_total_vs_paper": [len(sc_rows), 7980],
        "sc_A_vs_paper": [sum(1 for r in sc_rows if (r.get("grade") or "").strip() == "A"), 4098],
        "sc_B_vs_paper": [sum(1 for r in sc_rows if (r.get("grade") or "").strip() == "B"), 3882],
        "note": "snapshot cutoff 2026-10-29 predates the paper's final classification round; small offsets expected",
    }

    # distributions on the SC sample
    th_eff = [fnum(r, "mass_effective_einstein_radius") for r in sc_rows]
    th_sie = [fnum(r, "mass_einstein_radius") for r in sc_rows]
    mu = [fnum(r, "mass_magnification") for r in sc_rows]
    shear = [math.hypot(fnum(r, "mass_shear_gamma_1") or 0.0, fnum(r, "mass_shear_gamma_2") or 0.0)
             for r in sc_rows]
    out["sc_distributions"] = {
        "effective_einstein_radius_arcsec": dist(th_eff),
        "sie_einstein_radius_arcsec": dist(th_sie),
        "magnification": dist(mu),
        "external_shear_magnitude": dist(shear),
        "paper_reference": {"theta_eff_median": 0.85, "theta_eff_16_84": [0.61, 1.29],
                            "mu_median": 8.1, "mu_16_84": [4.2, 16.8],
                            "mu_gt60_count": 92},
        "magnification_gt_60_count": sum(1 for x in mu if x is not None and x > 60),
        "magnification_note": ("mass_magnification here is the lens_mass.csv derived-summary value, NOT the "
                               "paper Fig.14 total source magnification; the paper definition is computed "
                               "separately in sc_photometry_vis from photometry.csv (VIS band)"),
    }

    # ---------------------------------------------------------------- ECLIPSE photometry (paper magnification definition)
    # photometry.csv rows: unique_identifier, waveband, lensed_source_flux,
    # source_flux (unlensed), magnification. Paper Fig.14 uses the VIS band.
    vis_mag = {}          # uid -> list of max-lh magnifications across runs
    vis_ratio = []        # consistency: lensed/unlensed flux ratio vs magnification column
    with open(PHOTOMETRY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r.get("waveband") or "").strip() != "vis":
                continue
            uid = (r.get("unique_identifier") or "").strip()
            m = fnum(r, "magnification_max_lh")
            if uid and m is not None and m > 0:
                vis_mag.setdefault(uid, []).append(m)
            ls, us = fnum(r, "lensed_source_flux_max_lh"), fnum(r, "source_flux_max_lh")
            if ls and us and us > 0:
                vis_ratio.append(ls / us)
    sc_uids = {(r.get("unique_identifier") or "").strip() for r in sc_rows}
    vis_sc = [statistics.median(v) for uid, v in vis_mag.items() if uid in sc_uids]
    out["sc_photometry_vis"] = {
        "n_systems": len(vis_sc),
        "magnification_definition": "per-system median over modelling runs of magnification_max_lh "
                                    "(lensed/unlensed VIS source flux ratio), the paper's Fig.14 definition",
        "magnification": dist(vis_sc),
        "magnification_gt_60_count": sum(1 for x in vis_sc if x > 60),
        "paper_reference": {"mu_median": 8.1, "mu_16_84": [4.2, 16.8], "mu_gt60_count": 92},
        "flux_ratio_column_consistency_median": round(pct([x for x in vis_ratio if x > 0], 50), 3)
                                                if vis_ratio else None,
    }

    # ---------------------------------------------------------------- ECLIPSE-D
    ecl_d = {}
    with open(ECLD_KEY, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            uid = (r.get("unique_identifier") or "").strip()
            if uid:
                ecl_d[uid] = r
    z_l, logm, logm_lo, logm_hi = [], [], [], []
    z_pair_logm = []   # for Spearman(z_l vs logM*) sanity
    matched = 0
    for r in sc_rows:
        d = ecl_d.get((r.get("unique_identifier") or "").strip())
        if not d:
            continue
        matched += 1
        z = fnum(d, "eclipse_median_phz")
        m = fnum(d, "eclipse_log_survived_mass_med")
        if z is not None and 0.05 <= z <= 3.0:
            z_l.append(z)
        if m is not None and m > 0:
            logm.append(m)
            logm_lo.append(fnum(d, "eclipse_log_survived_mass_low"))
            logm_hi.append(fnum(d, "eclipse_log_survived_mass_upp"))
        if z is not None and m is not None:
            z_pair_logm.append((z, m))
    out["eclipse_d_matched_sc"] = matched
    out["sc_host_distributions"] = {
        "lens_photometric_z": dist(z_l),
        "log10_stellar_mass": dist(logm),
        "paper_reference": {"z_median": 0.68, "log_mstar_median": 11.39,
                            "log_mstar_16_84": [11.10, 11.71]},
    }

    # Spearman rank correlation z_l vs log M* (paper Fig 13 analogue: r_eff vs theta_E)
    if z_pair_logm:
        import bisect
        def spearman(pairs):
            xs = [p[0] for p in pairs]; ys = [p[1] for p in pairs]
            ax = sorted(xs); ay = sorted(ys)
            rxs = [bisect.bisect_left(ax, x) for x in xs]
            rys = [bisect.bisect_left(ay, y) for y in ys]
            mx = sum(rxs) / len(rxs); my = sum(rys) / len(rys)
            num = sum((a - mx) * (b - my) for a, b in zip(rxs, rys))
            den = math.sqrt(sum((a - mx) ** 2 for a in rxs) * sum((b - my) ** 2 for b in rys))
            return num / den if den > 0 else None
        out["sc_host_distributions"]["spearman_zl_vs_logmstar"] = round(spearman(z_pair_logm), 3)

    # ------------------------------------------------ physical Einstein radius / enclosed mass
    theta = [fnum(r, "mass_effective_einstein_radius") for r in sc_rows]
    uid_z = {r.get("unique_identifier", "").strip(): fnum(ecl_d.get(r.get("unique_identifier", "").strip(), {}), "eclipse_median_phz")
             for r in sc_rows}
    census = {str(zs): {"theta_E_kpc": [], "M_enc_thetaE_msun": []} for zs in Z_SOURCE_ARMS}
    skipped_no_z = 0
    for r in sc_rows:
        t = fnum(r, "mass_effective_einstein_radius")
        z = uid_z.get((r.get("unique_identifier") or "").strip())
        if t is None or z is None or not (0.05 <= z <= 3.0):
            skipped_no_z += 1
            continue
        for zs in Z_SOURCE_ARMS:
            if zs <= z + 0.05:
                continue
            sc = sigma_cr(z, zs, cosmo)
            if sc is None:
                continue
            dl = cosmo.angular_diameter_distance(z).to("m").value
            r_e = t * ARCSEC_RAD * dl
            m_enc = math.pi * r_e ** 2 * sc / MSUN
            census[str(zs)]["theta_E_kpc"].append(r_e / (MPC_M / 1000.0))
            census[str(zs)]["M_enc_thetaE_msun"].append(m_enc)
    out["physical_census_zs_arms"] = {
        zs: {
            "n": dist(c["theta_E_kpc"])["n"],
            "theta_E_kpc": dist(c["theta_E_kpc"]),
            "M_enclosed_thetaE_msun": dist(c["M_enc_thetaE_msun"]),
            "one_percent_of_enclosed_mass_msun": (
                round(pct(c["M_enc_thetaE_msun"], 50) * 0.01, 2) if c["M_enc_thetaE_msun"] else None),
        } for zs, c in census.items()
    }
    out["physical_census_limits_declared"] = [
        "z_source per system is NOT released in these CSVs: fixed arms 1.0/1.5/2.0 (arms with z_s <= z_l + 0.05 skipped per system)",
        "M(<theta_E) = pi R_E^2 Sigma_cr is exact for a singular isothermal sphere; released models are SIE+shear (good at population level, not per-lens precision)",
        "lens z is photometric (ECLIPSE-D median phz), not spectroscopic",
        "snapshot 2026-10-29 predates the paper's final classification (paper 7980 SC vs snapshot label counts)",
        "no SIDM quantity is computed here; census is the observable base only",
    ]

    # DESI spec-z availability in the object catalogue (context for future upgrades)
    n_desi = 0
    with open(OBJCAT, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if (r.get("desi_deflector_specz") or "").strip():
                n_desi += 1
    out["object_catalogue_desi_specz_rows"] = n_desi

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, indent=2, default=float), encoding="utf-8")
    print(json.dumps({k: out[k] for k in
                      ["paper_comparison_counts", "sc_distributions",
                       "sc_host_distributions", "physical_census_zs_arms"]},
                     indent=1, default=float)[:3500])
    print("wrote", OUT_JSON)


if __name__ == "__main__":
    main()
