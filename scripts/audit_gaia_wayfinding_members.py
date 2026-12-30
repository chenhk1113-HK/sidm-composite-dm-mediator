"""Characterise the Gaia DR4 measurements retrieved for the published Wayfinding members.

Answers, for the 2,242 published member stars:
  * how many resolve in DR4 at all;
  * how many survive the cone-corpus cuts (ruwe < 1.4, phot_g_mean_mag < 20) — the cone corpus
    kept only 7 of them, so this measures WHY;
  * kinematic coverage (proper motions, proper-motion errors, radial velocities, parallax
    significance);
  * per-stream counts after each cut, which is what a stream channel would actually be built from.

Deterministic: exact counts over the delivered rows, Wilson 95% intervals on the coverage
proportions (finite-sample widths, not credible intervals). No fit, no RNG.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "scripts/gaia_dr4_wayfinding_members_manifest.json"
MEMBERS = ROOT / "v0.3-prelim/data/external/wayfinding_ferguson2026/stream_candidate_members.parquet"
OUT = ROOT / "v0.3-prelim/data/results/gaia_dr4_wayfinding_members_audit.json"
RUWE_MAX, G_MAX = 1.4, 20.0


def wilson(k: int, n: int, z: float = 1.959963985):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    c = p + z * z / (2 * n)
    d = 1 + z * z / n
    return (round(max(0.0, (c - half) / d), 6), round(min(1.0, (c + half) / d), 6))


def f(row, key):
    v = row.get(key)
    if v in (None, "", "null", "NULL"):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def main() -> int:
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rows: dict[int, dict] = {}
    job_rows = []
    for label, rec in sorted(man["jobs"].items()):
        if rec.get("phase") != "COMPLETED":
            job_rows.append({"label": label, "phase": rec.get("phase"), "error": rec.get("error", "")[:120]})
            continue
        p = ROOT / rec["csv_path"]
        with open(p, newline="", encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            n = 0
            for row in rd:
                sid = row.get("source_id")
                if sid and sid.isdigit():
                    rows[int(sid)] = row
                    n += 1
        job_rows.append({"label": label, "phase": "COMPLETED", "rows_delivered": n,
                         "ids_requested": rec.get("ids_requested"), "md5": rec.get("md5"),
                         "adql_sha256": rec.get("adql_sha256"), "job_url": rec.get("job_url"),
                         "truncated": rec.get("truncated")})

    tbl = pq.read_table(MEMBERS).to_pydict()
    stream_of = {int(sid): tbl["stream_name"][i] for i, sid in enumerate(tbl["gaia_source_id"])}
    section_of = {int(sid): tbl["section"][i] for i, sid in enumerate(tbl["gaia_source_id"])}
    published_ids = sorted(stream_of)

    n_res = 0
    cut_ruwe = cut_mag = cut_both = 0
    rv_ok = pm_err_ok = plx_ok = plx_hi = sol_ok = 0
    ruwe_vals, mag_vals = [], []
    per_stream = defaultdict(lambda: {"published": 0, "resolved": 0, "pass_ruwe": 0, "pass_mag": 0,
                                      "pass_both": 0, "radial_velocity": 0})
    missing_ids = []
    for sid in published_ids:
        s = stream_of[sid]
        per_stream[s]["published"] += 1
        row = rows.get(sid)
        if row is None:
            missing_ids.append(sid)
            continue
        n_res += 1
        per_stream[s]["resolved"] += 1
        ru, gm = f(row, "ruwe"), f(row, "phot_g_mean_mag")
        ok_r = ru is not None and ru < RUWE_MAX
        ok_m = gm is not None and gm < G_MAX
        cut_ruwe += ok_r
        cut_mag += ok_m
        cut_both += (ok_r and ok_m)
        per_stream[s]["pass_ruwe"] += ok_r
        per_stream[s]["pass_mag"] += ok_m
        per_stream[s]["pass_both"] += (ok_r and ok_m)
        if f(row, "radial_velocity") is not None:
            rv_ok += 1
            per_stream[s]["radial_velocity"] += 1
        if f(row, "pmra_error") is not None and f(row, "pmdec_error") is not None:
            pm_err_ok += 1
        plx, plxE = f(row, "parallax"), f(row, "parallax_error")
        if plx is not None:
            plx_ok += 1
            if plxE and abs(plx) / plxE >= 5:
                plx_hi += 1
        if f(row, "solution_id") is not None:
            sol_ok += 1
        if ru is not None:
            ruwe_vals.append(ru)
        if gm is not None:
            mag_vals.append(gm)

    def cov(k):
        return {"k": k, "n": n_res, "fraction": round(k / max(1, n_res), 6), "wilson95": wilson(k, n_res)}

    out = {
        "_meta": {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "manifest": str(MANIFEST),
            "jobs": job_rows,
            "n_published_members": len(published_ids),
            "n_resolved_in_dr4": n_res,
            "query_policy": "no quality cuts applied in the TAP query",
            "corpus_cuts_tested": {"ruwe_lt": RUWE_MAX, "phot_g_mean_mag_lt": G_MAX},
            "deterministic_note": ("deterministic exact counts over delivered rows; Wilson intervals are "
                                   "finite-sample widths on coverage proportions, not credible intervals."),
            "member_ids_missing_in_dr4": missing_ids,
        },
        "coverage": {
            "resolved_fraction": {"k": n_res, "n": len(published_ids),
                                  "fraction": round(n_res / len(published_ids), 6),
                                  "wilson95": wilson(n_res, len(published_ids))},
            "pass_ruwe_only": cov(cut_ruwe),
            "pass_mag_only": cov(cut_mag),
            "pass_both_corpus_cuts": cov(cut_both),
            "radial_velocity_measured": cov(rv_ok),
            "proper_motion_errors_present": cov(pm_err_ok),
            "parallax_present": cov(plx_ok),
            "parallax_over_error_ge_5": cov(plx_hi),
            "solution_id_present": cov(sol_ok),
        },
        "value_ranges": {
            "ruwe_max": round(max(ruwe_vals), 4) if ruwe_vals else None,
            "phot_g_mean_mag_min_median_max": [round(min(mag_vals), 3),
                                               round(sorted(mag_vals)[len(mag_vals) // 2], 3),
                                               round(max(mag_vals), 3)] if mag_vals else None,
        },
        "by_stream": {s: per_stream[s] for s in sorted(per_stream, key=lambda s: -per_stream[s]["published"])},
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"published={len(published_ids)} resolved={n_res} missing={len(missing_ids)}")
    c = out["coverage"]
    for k in ("pass_ruwe_only", "pass_mag_only", "pass_both_corpus_cuts", "radial_velocity_measured",
              "proper_motion_errors_present", "parallax_over_error_ge_5", "solution_id_present"):
        v = c[k]
        print(f"  {k:32s} {v['k']:5d}/{v['n']:5d} = {100*v['fraction']:6.2f}%  wilson={v['wilson95']}")
    print("streams passing both cuts (top):")
    for s, v in list(out["by_stream"].items())[:12]:
        print(f"  {s:34s} pub={v['published']:4d} resolved={v['resolved']:4d} both={v['pass_both']:4d} rv={v['radial_velocity']:3d}")
    print(f"wrote {OUT}")
    print("AUDIT_MEMBERS_DONE exit=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
