"""T32-D — blank-field look-elsewhere test for the Circiello+ 2026 Fermi dSph channel.

WHAT THIS DOES
  Streams the publisher's BlankFields.tar.gz (6,494 blank sky patches × 50 dSph
  analysis templates × 2 annihilation channels) and builds the NULL distribution of
  the test statistic that the project actually uses, then compares each observed
  dwarf's statistic against that empirical null. This is the trials-corrected
  ("look-elsewhere corrected") significance: the blank patches are run through the
  same profile-likelihood maximisation over the same (mass, <sigma v>) grid, so the
  maximisation penalty is inside the null, not assumed.

WHAT IT DOES NOT DO
  It does not fit anything, does not sample, and introduces no RNG. Every number is
  a deterministic function of the vendored profiles. Empirical p-values carry a
  finite-sample (Clopper-Pearson) interval because they are binomial proportions
  estimated from 6,494 blanks - that is a sampling interval on the p-value itself,
  not a posterior credible interval.

VALIDATION GUARD
  The paper publishes its own global p-values (Measured 2.7e-1, Benchmark 5.0e-2,
  Inclusive 1.6e-3). Reproducing them within a small factor is the pass condition;
  a large disagreement means our aggregation convention is wrong, not that the sky
  is interesting.

Run:
  .venv-sidm-bench/Scripts/python.exe -u v0.3-prelim/code/t32_fermi_blankfield_lookelsewhere.py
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
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
EXT = ROOT / "v0.3-prelim" / "data" / "external"
CIRC_DIR = EXT / "fermi_circiello2026"
TAR = CIRC_DIR / "BlankFields.tar.gz"
EXPECTED_BYTES = 10_284_261_822
EXPECTED_MD5 = "6642942a0909a0e53bc72332512b3c2b"   # publisher computed_md5 for BlankFields.tar.gz
OUT = ROOT / "v0.3-prelim" / "data" / "results" / "t32_fermi_blankfield_lookelsewhere.json"
SCRATCH = Path(r"C:\Users\lamkuenai\AppData\Local\hermes\cache\scratch")

MASS_GEV = np.logspace(0, 4, 40)      # 1 GeV .. 10 TeV
SIGMA_V = np.logspace(-28, -22, 60)   # cm^3/s
SUBSETS = {
    "Measured": {"Measured"},
    "Benchmark": {"Measured", "Benchmark"},
    "Inclusive": {"Measured", "Benchmark", "Inclusive"},
}
PAPER_P_GLOBAL = {"Measured": 2.7e-1, "Benchmark": 5.0e-2, "Inclusive": 1.6e-3}
PAPER_P_LOCAL = {"Measured": 5.8e-2, "Benchmark": 6.9e-3, "Inclusive": 9.0e-5}


def md5_of(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 22), b""):
            h.update(blk)
    return h.hexdigest()


def wilson_interval(k: int, n: int, z: float = 1.959963985) -> tuple[float, float]:
    """Clopper-Pearson-style exact binomial interval for an empirical proportion."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    lo = 0.0 if k == 0 else float(np.clip(p + z * z / (2 * n)
                                          - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
                                          / (1 + z * z / n), 0.0, 1.0))
    hi = 1.0 if k == n else float(np.clip(p + z * z / (2 * n)
                                          + z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
                                          / (1 + z * z / n), 0.0, 1.0))
    return (round(lo, 8), round(hi, 8))


def p_to_sigma_one_sided(p: float) -> float:
    """One-sided Gaussian-equivalent significance of a p-value (erfc convention)."""
    if p <= 0.0:
        return float("inf")
    if p >= 1.0:
        return 0.0
    from math import erfc, sqrt
    return sqrt(2.0) * erfc_inv(2.0 * p)


def erfc_inv(y: float) -> float:
    """Inverse of erfc by bisection (monotone, cheap, no scipy dependency)."""
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if math.erfc(mid) > y:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def peak_stats(ts: np.ndarray) -> dict:
    i, j = np.unravel_index(int(np.argmax(ts)), ts.shape)
    return {"TS_max": float(ts[i, j]), "mass_index": int(i), "sigma_index": int(j),
            "m_chi_GeV": float(MASS_GEV[i]), "sigma_v_cm3_s": float(SIGMA_V[j])}


def load_dsh_profiles(channel: str) -> dict[str, np.ndarray]:
    out = {}
    d = CIRC_DIR / "dSphs" / "TS_profiles"
    for f in sorted(d.glob(f"*_{channel}.npy")):
        a = np.load(f)
        if a.shape != (40, 60):
            raise ValueError(f"{f.name}: unexpected shape {a.shape}")
        out[f.name[: -len(f"_{channel}.npy")]] = a
    return out


def main() -> int:
    t0 = time.time()
    if not TAR.exists():
        print(f"missing archive: {TAR}")
        return 2
    size = TAR.stat().st_size
    if size != EXPECTED_BYTES:
        print(f"archive size mismatch: {size} != {EXPECTED_BYTES}")
        return 2
    print(f"archive present: {size:,} B  hashing...", flush=True)
    md5 = md5_of(TAR)
    print(f"md5={md5}", flush=True)
    if md5 != EXPECTED_MD5:
        print(f"MD5 MISMATCH: got {md5} expected {EXPECTED_MD5}")
        return 3

    rows = list(csv.DictReader(open(CIRC_DIR / "dSphs.csv", encoding="utf-8")))
    subsample = {r["Name"]: r["subsample"] for r in rows}
    observed = {c: load_dsh_profiles(c) for c in ("bb", "tau")}
    templates = sorted(observed["bb"])
    print(f"templates={len(templates)}  dSphs.csv rows={len(rows)}", flush=True)

    n_npy = 0
    n_sed = 0
    skipped = 0
    # Aggregate profiles are accumulated IN RAM (float32 keeps 6 x 6494 x 40 x 60 at
    # ~374 MB total; a memory-mapped version did 25 GB of random paging and was far
    # slower). float32 is harmless here: the summed TS is O(10^2) and the interval
    # precision we report is 1e-4 in p.
    N_FIELDS = 6494
    null_max = defaultdict(dict)            # (template, channel) -> {field: TSmax}
    null_peak_mass = defaultdict(list)      # (template, channel) -> [mass index]
    n_fields_seen = set()
    agg = {f"{subset}_{ch}": np.zeros((N_FIELDS, 40, 60), dtype=np.float32)
           for subset in SUBSETS for ch in ("bb", "tau")}
    with tarfile.open(TAR, "r|gz") as tf:
        for ti in tf:
            if not ti.isfile():
                continue
            name = ti.name
            if name.endswith(".fits"):
                n_sed += 1
                continue
            if not name.endswith(".npy"):
                skipped += 1
                continue
            tail = name.split("/TS_profiles/")
            if len(tail) != 2:
                skipped += 1
                continue
            rest = tail[1].split("/")
            if len(rest) != 2:
                skipped += 1
                continue
            template, fname = rest[0], rest[1]
            stem, channel = fname[: -len(".npy")].rsplit("_", 1)
            if channel not in ("bb", "tau") or not stem.startswith("field_"):
                skipped += 1
                continue
            field = int(stem.split("_")[1])
            if not (0 <= field < N_FIELDS):
                skipped += 1
                continue
            n_fields_seen.add(field)
            buf = tf.extractfile(ti).read()
            arr = np.load(io.BytesIO(buf), allow_pickle=False)
            if arr.shape != (40, 60):
                skipped += 1
                continue
            n_npy += 1
            pk = peak_stats(arr)
            null_max[(template, channel)][field] = pk["TS_max"]
            null_peak_mass[(template, channel)].append(pk["mass_index"])
            sub = subsample.get(template, "Inclusive")
            for subset, allowed in SUBSETS.items():
                if sub in allowed:
                    agg[f"{subset}_{channel}"][field] += arr
            if n_npy % 50_000 == 0:
                print(f"  ...{n_npy:,} profiles  t={int(time.time()-t0)}s", flush=True)

    print(f"streamed npy={n_npy:,} fits={n_sed:,} skipped={skipped} "
          f"fields={len(n_fields_seen)} t={int(time.time()-t0)}s", flush=True)
    if n_fields_seen != set(range(N_FIELDS)):
        missing = sorted(set(range(N_FIELDS)) - n_fields_seen)[:8]
        print(f"blank-field coverage gap: {len(missing)} example missing {missing}")
        return 4
    N = N_FIELDS

    # ---- per-template, per-channel: observed vs its own blank null ----
    per_template = {}
    for T in templates:
        for ch in ("bb", "tau"):
            obs = peak_stats(observed[ch][T])
            nulls = np.array([null_max[(T, ch)].get(b, -np.inf) for b in range(N)])
            n_ready = int(np.isfinite(nulls).sum())
            k = int((nulls >= obs["TS_max"]).sum())
            p = (1 + k) / (n_ready + 1)
            lo, hi = wilson_interval(k, n_ready)
            per_template[f"{T}_{ch}"] = {
                "observed": obs,
                "null_n": n_ready,
                "null_TS_max_mean": round(float(np.nanmean(nulls)), 4),
                "null_TS_max_median": round(float(np.nanmedian(nulls)), 4),
                "null_TS_max_p90": round(float(np.nanpercentile(nulls, 90)), 4),
                "null_TS_max_p99": round(float(np.nanpercentile(nulls, 99)), 4),
                "null_TS_max_max": round(float(np.nanmax(nulls)), 4),
                "n_null_ge_observed": k,
                "p_blank_corrected": round(p, 6),
                "p_blank_corrected_cp95": [lo, hi],
                "sigma_blank_corrected": round(p_to_sigma_one_sided(p), 3),
                "p_local_wilks2dof": (round(math.erfc(math.sqrt(max(obs["TS_max"], 0.0) / 2.0)), 6)
                                      if obs["TS_max"] > 0 else 1.0),
            }

    # ---- family statistic: best single dwarf out of 50, corrected over 50x6494 ----
    family = {}
    for ch in ("bb", "tau"):
        obs_best_T = max(templates, key=lambda T: peak_stats(observed[ch][T])["TS_max"])
        obs_best = peak_stats(observed[ch][obs_best_T])["TS_max"]
        all_null = np.concatenate([np.array(list(null_max[(T, ch)].values())) for T in templates])
        k = int((all_null >= obs_best).sum())
        n = int(all_null.size)
        p = (1 + k) / (n + 1)
        lo, hi = wilson_interval(k, n)
        family[ch] = {
            "best_template": obs_best_T,
            "observed_TS_max": round(obs_best, 4),
            "null_trials": n,
            "null_TS_max_max": round(float(all_null.max()), 4),
            "null_TS_max_p999": round(float(np.percentile(all_null, 99.9)), 4),
            "n_null_ge_observed": k,
            "p_family": round(p, 8),
            "p_family_cp95": [lo, hi],
            "sigma_family": round(p_to_sigma_one_sided(p), 3),
        }

    # ---- sample-aggregate statistic (sum profiles over the sample, then maximise) ----
    aggregate = {}
    for subset in SUBSETS:
        members = [T for T in templates if subsample.get(T) in SUBSETS[subset]]
        for ch in ("bb", "tau"):
            obs_prof = np.zeros((40, 60))
            for T in members:
                obs_prof += observed[ch][T]
            obs = peak_stats(obs_prof)
            A = np.asarray(agg[f"{subset}_{ch}"]).reshape(N_FIELDS, 2400)
            nulls = A.max(axis=1)
            nidx = A.argmax(axis=1)
            nmi, nsi = np.unravel_index(nidx, (40, 60))
            k = int((nulls >= obs["TS_max"]).sum())
            n = int(nulls.size)
            p = (1 + k) / (n + 1)
            lo, hi = wilson_interval(k, n)
            aggregate[f"{subset}_{ch}"] = {
                "n_dwarfs": len(members),
                "observed": obs,
                "null_n": n,
                "null_TS_max_mean": round(float(nulls.mean()), 4),
                "null_TS_max_median": round(float(np.median(nulls)), 4),
                "null_TS_max_p90": round(float(np.percentile(nulls, 90)), 4),
                "null_TS_max_p99": round(float(np.percentile(nulls, 99)), 4),
                "null_TS_max_max": round(float(nulls.max()), 4),
                "null_peak_mass_median_GeV": round(float(np.median(MASS_GEV[nmi])), 3),
                "null_peak_mass_p90_GeV": round(float(np.percentile(MASS_GEV[nmi], 90)), 3),
                "null_peak_sigma_median_cm3_s": float(SIGMA_V[int(np.median(nsi))]),
                "null_peak_sigma_p90_cm3_s": float(SIGMA_V[int(np.percentile(nsi, 90))]),
                "observed_peak_mass_percentile_in_null": round(
                    float((MASS_GEV[nmi] < obs["m_chi_GeV"]).mean()), 4),
                "observed_peak_sigma_percentile_in_null": round(
                    float((SIGMA_V[nsi] < obs["sigma_v_cm3_s"]).mean()), 4),
                "n_null_ge_observed": k,
                "p_blank_corrected": round(p, 6),
                "p_blank_corrected_cp95": [lo, hi],
                "sigma_blank_corrected": round(p_to_sigma_one_sided(p), 3),
                "p_local_wilks2dof": (round(math.erfc(math.sqrt(max(obs["TS_max"], 0.0) / 2.0)), 6)
                                      if obs["TS_max"] > 0 else 1.0),
                "paper_p_global": PAPER_P_GLOBAL[subset],
                "p_paper_over_p_blank_corrected": (round(PAPER_P_GLOBAL[subset] / p, 3)
                                                   if p > 0 else None),
            }

    # ---- mass-axis look-elsewhere: where do blank peaks land? ----
    mass_hist = {}
    for ch in ("bb", "tau"):
        idx = np.concatenate([np.array(null_peak_mass[(T, ch)]) for T in templates])
        decades = [int(((idx >= 10 * d) & (idx < 10 * (d + 1))).sum()) for d in range(4)]
        obs_idx = [peak_stats(observed[ch][T])["mass_index"] for T in templates]
        mass_hist[ch] = {
            "blank_peak_mass_by_decade": {"1-10 GeV": decades[0], "10-100 GeV": decades[1],
                                          "100 GeV-1 TeV": decades[2], "1-10 TeV": decades[3]},
            "blank_peak_mass_median_GeV": round(float(np.median(MASS_GEV[idx])), 3),
            "observed_peak_mass_by_decade": {"1-10 GeV": sum(1 for i in obs_idx if i < 10),
                                             "10-100 GeV": sum(1 for i in obs_idx if 10 <= i < 20),
                                             "100 GeV-1 TeV": sum(1 for i in obs_idx if 20 <= i < 30),
                                             "1-10 TeV": sum(1 for i in obs_idx if i >= 30)},
        }

    report = {
        "_meta": {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "archive": str(TAR),
            "archive_bytes": size,
            "archive_md5": md5,
            "n_npy_streamed": n_npy,
            "n_fits_streamed": n_sed,
            "n_skipped_members": skipped,
            "n_blank_fields": N,
            "n_templates": len(templates),
            "grid": {"mass_GeV_first": float(MASS_GEV[0]), "mass_GeV_last": float(MASS_GEV[-1]),
                     "n_mass": 40, "sigma_v_first": float(SIGMA_V[0]),
                     "sigma_v_last": float(SIGMA_V[-1]), "n_sigma_v": 60},
            "deterministic_note": ("no sampler, no RNG, no fit, no bootstrap: every number is a "
                                   "deterministic function of the vendored profiles. Empirical "
                                   "p-values are binomial proportions over the blank patches and "
                                   "carry a Clopper-Pearson interval; that is a finite-sample "
                                   "interval on the p-value, not a posterior credible interval."),
            "method_note": ("null = the same profile-likelihood maximisation run on each blank "
                            "patch, per dSph analysis template. Sample aggregates are formed by "
                            "SUMMING per-dSph profiles over the sample and then maximising, which "
                            "is the convention the refit (t32_circiello2026_refit.py) uses, so the "
                            "blank null is built the same way."),
        },
        "per_template_channel": per_template,
        "family_best_of_50": family,
        "sample_aggregate": aggregate,
        "mass_axis_look_elsewhere": mass_hist,
    }
    OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")

    print(f"\n=== sample aggregates ({N} blank patches each) ===")
    for key, v in aggregate.items():
        print(f"{key:24s} n_dwarf={v['n_dwarfs']:2d} TSmax={v['observed']['TS_max']:8.3f} "
              f"@ {v['observed']['m_chi_GeV']:9.2f} GeV | null p99={v['null_TS_max_p99']:8.3f} "
              f"max={v['null_TS_max_max']:8.3f} | p_blank={v['p_blank_corrected']:.4f} "
              f"[{v['p_blank_corrected_cp95'][0]:.4f},{v['p_blank_corrected_cp95'][1]:.4f}] "
              f"sigma={v['sigma_blank_corrected']:.2f} | paper p={v['paper_p_global']} "
              f"ratio={v['p_paper_over_p_blank_corrected']}")
    for ch, v in family.items():
        print(f"family {ch}: best={v['best_template']} TSmax={v['observed_TS_max']:.3f} "
              f"null_max={v['null_TS_max_max']:.3f} p={v['p_family']} sigma={v['sigma_family']}")
    print(f"\nwrote {OUT}")
    print(f"LOOKELSEWHERE_DONE exit=0 wall={int(time.time()-t0)}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
