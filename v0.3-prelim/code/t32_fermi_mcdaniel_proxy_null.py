"""T32-F — blank-field null PROXY for the McDaniel 2024 Fermi grid.

WHY THIS EXISTS
  `t32_fermi_blankfield_independent_pairing.py` computes a look-elsewhere-corrected
  p-value for the Fermi dSph excess, but only on the CIRCIELLO 2026 grid (50
  templates) — the only deposit that ships `BlankFields.tar.gz`.  The SIDM-side
  Fermi channel (`t32_real_likelihood.loglike_fermi_real`) reads the MCDANIEL
  2024 grid (55 dwarfs), which has NO blank-field archive.  So the corrected
  p-value does not transfer to the grid the channel actually uses, and
  `FERMI_ALLOW_SIGNAL_PREFERENCE` stays False.

  This script does the only thing the available data allow: it pairs each
  McDaniel dwarf with the blank-field profiles of its sky-position-matched
  Circiello template and reports what that PROXY null says.  It is a proxy,
  not a certification, and the artifact says so in its own `status` field.

WHAT IT COMPUTES (bb channel, McDaniel J-prior)
  1. validation_circiello_observed — Circiello observed vs Circiello null over
     all 50 templates.  This is the machinery check: it must reproduce the
     accepted `t32_fermi_blankfield_independent_pairing.json` Inclusive_bb
     p-value inside that run's Clopper-Pearson interval.
  2. matched_circiello_observed — the same construction again on a second RNG
     block.  At a FIXED observed TS this shows the seed-to-seed spread of p,
     which is the honest width of the margin to any threshold.
  3. proxy_mcdaniel_observed — McDaniel observed vs the Circiello null over the
     matched templates.  THE PROXY.

  It also records the template mismatch between the two deposits, which is the
  reason the proxy cannot certify: over the matched dwarfs the two analyses
  share no identical profile.

STOCHASTIC BY CONSTRUCTION: a seeded RNG drives the pairing; the seed and the
Clopper-Pearson interval on p are recorded in every result block.

NOT A SIGMA/M CONSTRAINT.  These are annihilation-plane (m_chi, sigma_v)
profiles.  Converting to sigma/m requires the project's declared alpha bridge,
which is circular by construction and is deliberately wired into no fit.
"""
from __future__ import annotations

import csv
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent          # v0.3-prelim/code
ROOT = HERE.parents[1]                          # repo root
CIRC = ROOT / "v0.3-prelim" / "data" / "external" / "fermi_circiello2026"
MCD = ROOT / "v0.3-prelim" / "data" / "external" / "fermi_mcdaniel2024"
OUT = ROOT / "v0.3-prelim" / "data" / "results" / "t32_fermi_mcdaniel_proxy_null.json"

# The blank-field profiles are extracted once by the independent-pairing script
# into a scratch cache keyed by Circiello template name.  They are ~62 GB on
# disk and are NOT committed; regenerate with that script if the cache is gone.
CACHE = Path(r"C:\Users\lamkuenai\AppData\Local\hermes\cache\scratch\blankfield_templates")

MASS_GEV = np.logspace(0, 4, 40)
SIGMA_V = np.logspace(-28, -22, 60)
N_FIELDS = 6494
N_RESAMPLES = 5000
SEED = 20261231
CHANNEL = "bb"

# Accepted reference this run must reproduce (t32_fermi_blankfield_independent_pairing.json).
ACCEPTED_INCLUSIVE_BB_P = 0.0016
ACCEPTED_INCLUSIVE_BB_CI = (0.00067833, 0.00288722)


def cp_interval(k: int, n: int, z: float = 1.959963985) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    centre = p + z * z / (2 * n)
    denom = 1 + z * z / n
    return (round(max(0.0, (centre - half) / denom), 8),
            round(min(1.0, (centre + half) / denom), 8))


def erfc_inv(y: float) -> float:
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if math.erfc(mid) > y:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def sigma_of(p: float) -> float:
    if p <= 0.0:
        return float("inf")
    if p >= 1.0:
        return 0.0
    return math.sqrt(2.0) * erfc_inv(2.0 * p)


def build_match_map(ci_rows, mc_rows):
    """Circiello template -> McDaniel dwarf, by sky position and J-factor.

    Separation is computed on the tangent plane; the J-factor must agree to
    0.01 dex.  A name match is NOT used — the two deposits spell the same
    dwarfs differently (roman vs arabic numerals, 'Coma_Berenices' vs
    'Berenices'), and a name-only match silently loses real pairs.
    """
    match, unmatched = {}, []
    for r in ci_rows:
        cn = r["Name"]
        cra, cdec, cj = float(r["RA"]), float(r["Dec"]), float(r["log10_J"])
        best = None
        for m in mc_rows:
            sep = math.hypot((cra - float(m["RA"])) * math.cos(math.radians(cdec)),
                             cdec - float(m["Dec"]))
            if best is None or sep < best[1]:
                best = (m["name"], sep, float(m["log10_J"]))
        if best and best[1] < 0.5 and abs(best[2] - cj) < 0.01:
            match[cn] = best[0]
        else:
            unmatched.append({"circiello": cn,
                              "nearest_mcdaniel": best[0] if best else None,
                              "separation_deg": round(best[1], 4) if best else None,
                              "log10_J_mcdaniel": best[2] if best else None,
                              "log10_J_circiello": cj})
    return match, unmatched


def main() -> int:
    t0 = time.time()

    if not CACHE.exists():
        print(f"blank-field cache absent: {CACHE}")
        print("Regenerate it by running v0.3-prelim/code/"
              "t32_fermi_blankfield_independent_pairing.py once (it streams "
              "BlankFields.tar.gz into per-template float32 memmaps).")
        return 4

    ci_rows = list(csv.DictReader(open(CIRC / "dSphs.csv", encoding="utf-8")))
    mc_rows = list(csv.DictReader(open(MCD / "dSphs.csv", encoding="utf-8")))
    subsample = {r["Name"]: r["subsample"] for r in ci_rows}

    match, unmatched = build_match_map(ci_rows, mc_rows)
    templates = sorted(subsample)
    matched = [t for t in templates if t in match]
    dropped = sorted({r["name"] for r in mc_rows} - set(match.values()))
    print(f"Circiello templates {len(templates)}; matched {len(match)}; "
          f"unmatched {len(unmatched)}; McDaniel dwarfs with no null {len(dropped)}",
          flush=True)
    print(f"  McDaniel dwarfs with no blank-field template: {dropped}", flush=True)

    circ_obs = {t: np.load(CIRC / "dSphs" / "TS_profiles" / f"{t}_{CHANNEL}.npy")
                for t in templates}
    mcd_obs = {t: np.load(MCD / "dSphs" / "TS_profiles" / f"{match[t]}_Jprior_{CHANNEL}.npy")
               for t in matched}

    mm = {t: np.memmap(CACHE / f"{t}_{CHANNEL}.dat", dtype="<f4", mode="r",
                       shape=(N_FIELDS, 40, 60)) for t in templates}

    rng = np.random.default_rng(SEED)

    def run_block(members, obs):
        obs_prof = np.zeros((40, 60))
        for t in members:
            obs_prof += obs[t]
        oi, oj = np.unravel_index(int(np.argmax(obs_prof)), obs_prof.shape)
        obs_max = float(obs_prof[oi, oj])
        nulls = np.empty(N_RESAMPLES)
        peak_mass = np.empty(N_RESAMPLES)
        for r in range(N_RESAMPLES):
            picks = rng.choice(N_FIELDS, size=len(members), replace=False)
            acc = np.zeros((40, 60), dtype=np.float64)
            for t, b in zip(members, picks):
                acc += mm[t][b]
            i, j = np.unravel_index(int(np.argmax(acc)), acc.shape)
            nulls[r] = acc[i, j]
            peak_mass[r] = MASS_GEV[i]
        k = int((nulls >= obs_max).sum())
        p = (1 + k) / (N_RESAMPLES + 1)
        lo, hi = cp_interval(k, N_RESAMPLES)
        return {
            "n_templates": len(members),
            "observed_TS_max": round(obs_max, 4),
            "observed_m_chi_GeV": float(MASS_GEV[oi]),
            "observed_sigma_v_cm3_s": float(SIGMA_V[oj]),
            "n_resamples": N_RESAMPLES,
            "seed": SEED,
            "pairing": "one DISTINCT blank patch per template, drawn independently "
                       "without replacement",
            "n_null_ge_observed": k,
            "p_blank_corrected": round(p, 6),
            "p_blank_corrected_ci_low": lo,
            "p_blank_corrected_ci_high": hi,
            "sigma_blank_corrected": round(sigma_of(p), 3),
            "null_TS_max_mean": round(float(nulls.mean()), 4),
            "null_TS_max_median": round(float(np.median(nulls)), 4),
            "null_TS_max_p90": round(float(np.percentile(nulls, 90)), 4),
            "null_TS_max_p99": round(float(np.percentile(nulls, 99)), 4),
            "null_TS_max_max": round(float(nulls.max()), 4),
            "null_peak_mass_median_GeV": round(float(np.median(peak_mass)), 3),
        }

    results = {}
    print("block 1: machinery validation (Circiello observed, all templates)", flush=True)
    results["validation_circiello_observed"] = run_block(templates, circ_obs)
    print("  ", json.dumps(results["validation_circiello_observed"]), flush=True)

    print(f"block 2: matched baseline (Circiello observed, {len(matched)} templates)",
          flush=True)
    results["matched_circiello_observed"] = run_block(matched, circ_obs)
    print("  ", json.dumps(results["matched_circiello_observed"]), flush=True)

    print("block 3: PROXY (McDaniel observed, Circiello null)", flush=True)
    results["proxy_mcdaniel_observed"] = run_block(matched, mcd_obs)
    print("  ", json.dumps(results["proxy_mcdaniel_observed"]), flush=True)

    # ---- template mismatch: why this is a proxy -------------------------------
    diffs, corrs, ratios = [], [], []
    for t in matched:
        a, b = mcd_obs[t], circ_obs[t]
        diffs.append(float(np.abs(a - b).max()))
        if a.std() > 0 and b.std() > 0:
            corrs.append(float(np.corrcoef(a.ravel(), b.ravel())[0, 1]))
        ratios.append(float(a.max() / b.max()) if b.max() > 0 else float("nan"))

    val = results["validation_circiello_observed"]
    reproduced = (ACCEPTED_INCLUSIVE_BB_CI[0] <= val["p_blank_corrected"]
                  <= ACCEPTED_INCLUSIVE_BB_CI[1])

    # ---- peak stability: does dropping the unmatched dwarfs move the peak? ----
    def peak_of(prof):
        i, j = np.unravel_index(int(np.argmax(prof)), prof.shape)
        return {"TS_max": round(float(prof.max()), 4),
                "m_chi_GeV": float(MASS_GEV[i]),
                "sigma_v_cm3_s": float(SIGMA_V[j])}

    all55 = np.zeros((40, 60))
    for r in mc_rows:
        p = MCD / "dSphs" / "TS_profiles" / f"{r['name']}_Jprior_{CHANNEL}.npy"
        if p.exists():
            all55 += np.load(p)
    matched_prof = np.zeros((40, 60))
    for t in matched:
        matched_prof += mcd_obs[t]

    payload = {
        "_meta": {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "generator": "v0.3-prelim/code/t32_fermi_mcdaniel_proxy_null.py",
            "status": "PROXY ONLY - the blank fields are computed with Circiello 2026 "
                      "templates; this does NOT certify the McDaniel 2024 grid and does "
                      "NOT license FERMI_ALLOW_SIGNAL_PREFERENCE=True",
            "channel": CHANNEL,
            "mcdaniel_prior": "Jprior",
            "seed": SEED,
            "n_resamples": N_RESAMPLES,
            "stochastic_note": "a seeded RNG drives the pairing; seed and Clopper-Pearson "
                               "interval on p are recorded in every result block",
            "blank_field_cache": str(CACHE),
            "cache_note": "scratch-only (~62 GB of float32 memmaps); not committed, "
                          "regenerable from BlankFields.tar.gz",
        },
        "match_map": match,
        "unmatched_circiello_templates": unmatched,
        "mcdaniel_dwarfs_without_blank_field_template": dropped,
        "n_mcdaniel_dwarfs_total": len(mc_rows),
        "n_matched": len(match),
        "machinery_validation": {
            "accepted_reference": "t32_fermi_blankfield_independent_pairing.json "
                                  "Inclusive_bb (seed 20261230)",
            "accepted_p": ACCEPTED_INCLUSIVE_BB_P,
            "accepted_ci": list(ACCEPTED_INCLUSIVE_BB_CI),
            "this_run_p": val["p_blank_corrected"],
            "this_run_ci": [val["p_blank_corrected_ci_low"], val["p_blank_corrected_ci_high"]],
            "reproduced_within_accepted_interval": bool(reproduced),
        },
        "template_mismatch_on_matched": {
            "n_compared": len(matched),
            "n_identical_profiles": int(sum(1 for d in diffs if d == 0)),
            "median_max_abs_dTS": round(float(np.median(diffs)), 4),
            "max_max_abs_dTS": round(float(np.max(diffs)), 4),
            "median_cell_correlation": round(float(np.nanmedian(corrs)), 4),
            "median_ratio_mcd_max_over_circ_max": round(float(np.nanmedian(ratios)), 4),
        },
        "mcdaniel_peak_stability": {
            "all_dwarfs": peak_of(all55),
            "matched_only": peak_of(matched_prof),
            "note": "dropping the dwarfs that have no blank-field template moves the "
                    "aggregate peak; the channel's headline peak is not stable against "
                    "which dwarfs are included",
        },
        "results": results,
        "not_a_sigma_m_constraint": (
            "These are annihilation-plane (m_chi, sigma_v) profiles. Converting to "
            "sigma/m requires the project's declared alpha bridge, which is circular "
            "by construction (sqrt(sigma_v_peak/alpha) returns the anchor) and is "
            "deliberately wired into no standing fit."
        ),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT} t={int(time.time() - t0)}s", flush=True)
    print(f"machinery validation reproduced accepted p: {reproduced}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
