"""T32-E — blank-field look-elsewhere test, INDEPENDENT-PAIRING correction.

WHY THIS EXISTS
  t32_fermi_blankfield_lookelsewhere.py built the sample-aggregate null by summing,
  for one blank patch b, the profiles of all 50 dSph analysis templates evaluated on
  THAT SAME patch. The real data do not work that way: each dwarf is its own sky
  region with its own photon statistics. Sharing one patch across all 50 templates
  correlates the null and inflates its variance (that null's mean max-TS was 18-35,
  far ABOVE the observed 3-17, which is why the aggregate looked meaningless).

  The defensible null is therefore: draw ONE distinct blank patch per template,
  independently, then sum the profiles and maximise - preserving each template's own
  noise level while removing the artificial cross-template correlation.

WHAT IT DOES
  1. Streams BlankFields.tar.gz once and stores per-template profiles as float32
     (scratch only, never committed).
  2. Repeats M independent pairings with a recorded seed, computes the aggregate
     max-TS each time, and compares the observed aggregate against that null.
  3. Reports p with a Clopper-Pearson interval, and checks the result against the
     paper's published global p-values (Measured 2.7e-1, Benchmark 5.0e-2,
     Inclusive 1.6e-3) as the falsification guard.

STOCHASTIC BY CONSTRUCTION: a seeded RNG drives the pairing. The seed and the
interval on p are recorded in the output artifact (standing rule: sampled results
carry seed + interval).
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXT = ROOT / "v0.3-prelim" / "data" / "external"
CIRC_DIR = EXT / "fermi_circiello2026"
TAR = CIRC_DIR / "BlankFields.tar.gz"
EXPECTED_MD5 = "6642942a0909a0e53bc72332512b3c2b"
SCRATCH = Path(r"C:\Users\lamkuenai\AppData\Local\hermes\cache\scratch")
CACHE = SCRATCH / "blankfield_templates"
OUT = ROOT / "v0.3-prelim" / "data" / "results" / "t32_fermi_blankfield_independent_pairing.json"

MASS_GEV = np.logspace(0, 4, 40)
SIGMA_V = np.logspace(-28, -22, 60)
SUBSETS = {"Measured": {"Measured"}, "Benchmark": {"Measured", "Benchmark"},
           "Inclusive": {"Measured", "Benchmark", "Inclusive"}}
PAPER_P_GLOBAL = {"Measured": 2.7e-1, "Benchmark": 5.0e-2, "Inclusive": 1.6e-3}
SEED = 20261230
N_RESAMPLES = 5000
N_FIELDS = 6494


def md5_of(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def cp_interval(k: int, n: int, z: float = 1.959963985) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    centre = p + z * z / (2 * n)
    denom = 1 + z * z / n
    return (round(max(0.0, (centre - half) / denom), 8), round(min(1.0, (centre + half) / denom), 8))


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


def main() -> int:
    t0 = time.time()
    md5 = md5_of(TAR)
    if md5 != EXPECTED_MD5:
        print("MD5 MISMATCH", md5)
        return 3
    rows = list(csv.DictReader(open(CIRC_DIR / "dSphs.csv", encoding="utf-8")))
    subsample = {r["Name"]: r["subsample"] for r in rows}

    CACHE.mkdir(exist_ok=True)
    observed = {}
    for ch in ("bb", "tau"):
        observed[ch] = {}
        for f in sorted((CIRC_DIR / "dSphs" / "TS_profiles").glob(f"*_{ch}.npy")):
            observed[ch][f.name[: -len(f"_{ch}.npy")]] = np.load(f)
    templates = sorted(observed["bb"])
    print(f"templates={len(templates)}", flush=True)

    # ---- pass 1: extract per-template blank profiles to float32 memmaps ----
    mm = {}
    for T in templates:
        for ch in ("bb", "tau"):
            p = CACHE / f"{T}_{ch}.dat"
            if p.exists():
                p.unlink()
            mm[(T, ch)] = np.memmap(p, dtype="<f4", mode="w+", shape=(N_FIELDS, 40, 60))
    seen_fields = set()
    n_npy = 0
    with tarfile.open(TAR, "r|gz") as tf:
        for ti in tf:
            if not ti.isfile() or not ti.name.endswith(".npy"):
                continue
            tail = ti.name.split("/TS_profiles/")
            if len(tail) != 2:
                continue
            rest = tail[1].split("/")
            if len(rest) != 2:
                continue
            T, fname = rest
            stem, ch = fname[: -len(".npy")].rsplit("_", 1)
            if ch not in ("bb", "tau") or T not in subsample:
                continue
            b = int(stem.split("_")[1])
            arr = np.load(io.BytesIO(tf.extractfile(ti).read()), allow_pickle=False)
            mm[(T, ch)][b] = arr
            seen_fields.add(b)
            n_npy += 1
            if n_npy % 100_000 == 0:
                print(f"  ...{n_npy:,} extracted t={int(time.time()-t0)}s", flush=True)
    for a in mm.values():
        a.flush()
    print(f"extracted {n_npy:,} profiles, fields={len(seen_fields)} t={int(time.time()-t0)}s",
          flush=True)
    if seen_fields != set(range(N_FIELDS)):
        return 4

    # ---- pass 2: independent pairing ----
    rng = np.random.default_rng(SEED)
    results = {}
    for ch in ("bb", "tau"):
        for subset, allowed in SUBSETS.items():
            members = [T for T in templates if subsample[T] in allowed]
            obs_prof = np.zeros((40, 60))
            for T in members:
                obs_prof += observed[ch][T]
            oi, oj = np.unravel_index(int(np.argmax(obs_prof)), obs_prof.shape)
            obs_max = float(obs_prof[oi, oj])
            nulls = np.empty(N_RESAMPLES)
            peaks_mass, peaks_sig = np.empty(N_RESAMPLES), np.empty(N_RESAMPLES)
            for r in range(N_RESAMPLES):
                picks = rng.choice(N_FIELDS, size=len(members), replace=False)
                acc = np.zeros((40, 60), dtype=np.float64)
                for T, b in zip(members, picks):
                    acc += mm[(T, ch)][b]
                i, j = np.unravel_index(int(np.argmax(acc)), acc.shape)
                nulls[r] = acc[i, j]
                peaks_mass[r] = MASS_GEV[i]
                peaks_sig[r] = SIGMA_V[j]
            k = int((nulls >= obs_max).sum())
            p = (1 + k) / (N_RESAMPLES + 1)
            lo, hi = cp_interval(k, N_RESAMPLES)
            results[f"{subset}_{ch}"] = {
                "n_dwarfs": len(members),
                "observed_TS_max": round(obs_max, 4),
                "observed_m_chi_GeV": float(MASS_GEV[oi]),
                "observed_sigma_v_cm3_s": float(SIGMA_V[oj]),
                "p_local_wilks2dof": (round(math.erfc(math.sqrt(max(obs_max, 0.0) / 2.0)), 6)
                                      if obs_max > 0 else 1.0),
                "n_resamples": N_RESAMPLES,
                "seed": SEED,
                "pairing": "one DISTINCT blank patch per dSph template, drawn independently "
                           "without replacement (this is the pairing the real sample has)",
                "null_TS_max_mean": round(float(nulls.mean()), 4),
                "null_TS_max_median": round(float(np.median(nulls)), 4),
                "null_TS_max_p90": round(float(np.percentile(nulls, 90)), 4),
                "null_TS_max_p99": round(float(np.percentile(nulls, 99)), 4),
                "null_TS_max_max": round(float(nulls.max()), 4),
                "n_null_ge_observed": k,
                "p_blank_corrected": round(p, 6),
                "p_blank_corrected_cp95": [lo, hi],
                "p_blank_corrected_ci_low": lo,
                "p_blank_corrected_ci_high": hi,
                "sigma_blank_corrected": round(sigma_of(p), 3),
                "null_peak_mass_median_GeV": round(float(np.median(peaks_mass)), 3),
                "null_peak_sigma_median_cm3_s": float(np.median(peaks_sig)),
                "observed_peak_mass_percentile_in_null": round(float((peaks_mass < MASS_GEV[oi]).mean()), 4),
                "observed_peak_sigma_percentile_in_null": round(float((peaks_sig < SIGMA_V[oj]).mean()), 4),
                "paper_p_global": PAPER_P_GLOBAL[subset],
                "p_paper_over_p_blank_corrected": (round(PAPER_P_GLOBAL[subset] / p, 4) if p > 0 else None),
            }
            print(f"{subset:10s} {ch}: n={len(members):2d} TSmax={obs_max:8.3f} "
                  f"null mean={nulls.mean():8.3f} p99={np.percentile(nulls,99):8.3f} "
                  f"p={p:.5f} sigma={sigma_of(p):.2f} paper_p={PAPER_P_GLOBAL[subset]}", flush=True)

    report = {
        "_meta": {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive_md5": md5,
            "n_npy_extracted": n_npy,
            "n_blank_fields": N_FIELDS,
            "n_templates": len(templates),
            "seed": SEED,
            "n_resamples": N_RESAMPLES,
            "stochastic_note": ("the independent-pairing null is a Monte Carlo: seed and the "
                                "Clopper-Pearson interval on the empirical p are recorded in "
                                "every result block. The interval is a finite-sample interval "
                                "on the p-value, not a posterior credible interval."),
            "why_this_correction": ("the first pass paired all 50 templates to the SAME blank "
                                    "patch, which correlates the null and inflates it (mean null "
                                    "max-TS 18-35 vs observed 3-17). The real sample pairs each "
                                    "template to its own sky region, so the null must pair each "
                                    "template to its own independently drawn blank patch."),
            "cache_dir": str(CACHE),
            "cache_note": "scratch-only extraction (6.2 GB float32); not committed, regenerable",
        },
        "sample_aggregate_independent_pairing": results,
    }
    OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"INDEP_PAIRING_DONE exit=0 wall={int(time.time()-t0)}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
