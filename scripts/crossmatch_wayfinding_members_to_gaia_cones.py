"""Cross-match the Wayfinding+2026 stream candidate members against the delivered
Gaia DR4 cone corpus (124 galstreams track-node cones + 60 field controls).

Question answered: are the published stream MEMBER stars inside the corpus this
project already pulled, and do they survive the corpus quality cuts (RUWE <= 1.4,
G <= 20)? That decides whether the stream channel can be built on Wayfinding members
using the data already on disk, or whether a dedicated member query is required.

Deterministic: no RNG, no fit. Counts and coverage fractions only; coverage fractions
carry Wilson 95% intervals because they are finite-sample proportions.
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
EXT = ROOT / "v0.3-prelim" / "data" / "external"
CONES = EXT / "gaia_dr4"
MEMBERS = EXT / "wayfinding_ferguson2026" / "stream_candidate_members.parquet"
MANIFEST = ROOT / "scripts" / "gaia_dr4_cone_manifest.json"
OUT = ROOT / "v0.3-prelim" / "data" / "results" / "wayfinding_members_gaia_cone_crossmatch.json"


def wilson(k: int, n: int, z: float = 1.959963985) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    c = p + z * z / (2 * n)
    d = 1 + z * z / n
    return (round(max(0.0, (c - half) / d), 6), round(min(1.0, (c + half) / d), 6))


def main() -> int:
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    jobs = man["jobs"]
    n_completed_jobs = sum(1 for v in jobs.values() if v.get("phase") == "COMPLETED")
    # the manifest stores no csv path; the delivered corpus is addressed by directory
    # (stream_cones/<track>[#partN].csv, field_cones/field_NN.csv), and the group is the
    # label before any '#part' suffix
    file_group = {}
    for sub in ("stream_cones", "field_cones"):
        d = CONES / sub
        if d.exists():
            for p in sorted(d.glob("*.csv")):
                file_group[str(p)] = p.name[: -len(".csv")].split("#")[0]

    corpus_ids: dict[int, list[str]] = defaultdict(list)
    quality: dict[int, tuple[float | None, float | None]] = {}
    n_rows = 0
    files_read = 0
    for path, label in sorted(file_group.items()):
        p = Path(path)
        if not p.exists():
            print(f"missing delivered file: {p}")
            continue
        files_read += 1
        with open(p, newline="", encoding="utf-8") as fh:
            rd = csv.DictReader(fh)
            cols = rd.fieldnames or []
            id_col = next((c for c in cols if c.endswith("source_id")), None)
            ruwe_col = next((c for c in cols if c.lower().endswith("ruwe")), None)
            mag_col = next((c for c in cols if "phot_g_mean_mag" in c.lower()), None)
            if id_col is None:
                print(f"no source_id column in {p}")
                continue
            for row in rd:
                n_rows += 1
                try:
                    sid = int(row[id_col])
                except (TypeError, ValueError):
                    continue
                corpus_ids[sid].append(label)
                ru = row.get(ruwe_col) if ruwe_col else None
                gm = row.get(mag_col) if mag_col else None
                quality[sid] = (float(ru) if ru not in (None, "", "null") else None,
                                float(gm) if gm not in (None, "", "null") else None)

    tbl = pq.read_table(MEMBERS).to_pydict()
    n_members = len(tbl["gaia_source_id"])
    per_stream = Counter()
    per_stream_hit = Counter()
    section_hit = Counter()
    section_total = Counter()
    hits = []
    for i, sid in enumerate(tbl["gaia_source_id"]):
        stream = tbl["stream_name"][i]
        section = tbl["section"][i]
        per_stream[stream] += 1
        section_total[section] += 1
        if sid in corpus_ids:
            per_stream_hit[stream] += 1
            section_hit[section] += 1
            ru, gm = quality.get(sid, (None, None))
            hits.append({"gaia_source_id": sid, "stream_name": stream, "section": section,
                         "in_groups": sorted(set(corpus_ids[sid])),
                         "n_cones_containing": len(set(corpus_ids[sid])),
                         "ruwe_in_corpus": ru, "phot_g_mean_mag_in_corpus": gm,
                         "member_phot_g_mean_mag": tbl["phot_g_mean_mag"][i],
                         "member_parallax_mas": tbl["parallax"][i],
                         "member_parallax_error_mas": tbl["parallax_error"][i]})

    k = len(hits)
    by_section = {s: {"total": section_total[s], "in_corpus": section_hit[s],
                      "fraction": round(section_hit[s] / max(1, section_total[s]), 6),
                      "wilson95": wilson(section_hit[s], section_total[s])}
                  for s in section_total}
    per_stream_tbl = {s: {"total": per_stream[s], "in_corpus": per_stream_hit[s],
                          "fraction": round(per_stream_hit[s] / max(1, per_stream[s]), 6)}
                      for s in sorted(per_stream, key=lambda s: -per_stream[s])}
    report = {
        "_meta": {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "members_file": str(MEMBERS),
            "n_members": n_members,
            "n_corpus_files_read": files_read,
            "n_corpus_rows": n_rows,
            "n_corpus_distinct_source_id": len(corpus_ids),
            "n_completed_manifest_jobs": n_completed_jobs,
            "corpus_cuts_declared_by_fetcher": {"ruwe_max": 1.4, "phot_g_mean_mag_max": 20.0},
            "deterministic_note": ("no RNG, no fit, no sampler: exact set membership counts. "
                                   "Wilson intervals are finite-sample intervals on coverage "
                                   "proportions, not credible intervals."),
            "members_have_no_radial_velocity": True,
        },
        "totals": {
            "members_in_corpus": k,
            "coverage_fraction": round(k / max(1, n_members), 6),
            "coverage_wilson95": wilson(k, n_members),
        },
        "by_section": by_section,
        "by_stream": per_stream_tbl,
        "matched_members": hits,
    }
    OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"members={n_members} corpus_rows={n_rows:,} corpus_ids={len(corpus_ids):,}")
    print(f"in corpus: {k} ({100*k/max(1,n_members):.2f}%) wilson95={wilson(k, n_members)}")
    for s, v in by_section.items():
        print(f"  {s:45s} {v['in_corpus']:5d}/{v['total']:5d} = {100*v['fraction']:6.2f}%")
    print("top streams:", {s: per_stream_tbl[s]["in_corpus"] for s in list(per_stream_tbl)[:10]})
    print(f"wrote {OUT}")
    print("CROSSMATCH_DONE exit=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
