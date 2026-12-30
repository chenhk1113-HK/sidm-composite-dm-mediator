#!/usr/bin/env python3
"""Audit the Gaia DR4 stream-cone / field-control pull against its manifest.

Checks, in order:
  1. every COMPLETED manifest job has its CSV on disk with the recorded byte
     size and the recorded MD5, and its recomputed row count matches;
  2. every stored ADQL SHA-256 is reproducible from the vendored galstreams
     track nodes by re-running the fetcher's own sample_nodes/build_query, and
     the match identifies WHICH cone slice that file covers (the strong check;
     the stored adql_head is kept only as a weak consistency print);
  3. cone coverage per track = union of verified slices / sampled cones;
  4. data quality per group: rows, duplicate source_ids, distinct solution_ids,
     g.ruwe / magnitude distribution;
  5. match yield at cone centres: nearest Gaia source and the fraction inside
     1 / 3 / 5 arcsec, separately for stream tracks and field controls.

Deterministic: no sampler, no RNG of its own, no fitted quantity.
Writes v0.3-prelim/data/results/gaia_dr4_stream_field_audit.json.
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FETCH = REPO / "scripts" / "fetch_gaia_stream_field_cones.py"
MANIFEST = REPO / "scripts" / "gaia_dr4_cone_manifest.json"
OUT_JSON = REPO / "v0.3-prelim" / "data" / "results" / "gaia_dr4_stream_field_audit.json"

_spec = importlib.util.spec_from_file_location("gaiafetch", FETCH)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

ARC_BINS = (1.0, 3.0, 5.0)


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def base_label(label: str) -> str:
    return label.split("#", 1)[0]


def file_for(rec: dict) -> Path:
    base = base_label(rec["label"])
    if rec.get("field_control"):
        return G.FIELD_DIR / f"{base.replace('field_', 'field_')}.csv"
    name = rec["track_file"].replace("track.st.", "").replace(".ecsv", "")
    if "#part" in rec["label"]:
        return G.STREAM_DIR / f"{name}.part{rec['label'].split('#part', 1)[1]}.csv"
    return G.STREAM_DIR / f"{name}.csv"


def read_csv_rows(path: Path):
    """Yield (source_id, ra, dec, ruwe, mag, solution_id) from a TAP CSV."""
    with open(path, newline="", encoding="utf-8", errors="replace") as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            try:
                sid = row["source_id"]
                ra = float(row["ra"])
                dec = float(row["dec"])
            except (KeyError, ValueError):
                continue
            def f(key):
                v = row.get(key, "")
                try:
                    return float(v)
                except (TypeError, ValueError):
                    return None
            # TAP CSV headers are unqualified ("ruwe"), the SELECT list is qualified
            # ("g.ruwe"); accept either spelling so the cuts are actually audited.
            def pick(*keys):
                for key in keys:
                    v = f(key)
                    if v is not None:
                        return v
                return None
            yield (sid, ra, dec, pick("ruwe", "g.ruwe"),
                   pick("phot_g_mean_mag", "g.phot_g_mean_mag"),
                   row.get("solution_id") or row.get("solution_reference_frame_id"),
                   pick("radial_velocity", "g.radial_velocity"),
                   pick("pmra_error", "g.pmra_error"))


def wilson_interval(k: int, n: int, z: float = 1.96) -> dict:
    """Wilson score interval for a proportion estimated from n independent bins.

    Used for the cone-match fractions: they are estimates from a finite number of sampled
    cones, so they carry an interval.  This is a binomial sampling interval, NOT a posterior
    credible interval - no sampler ran here.
    """
    if n <= 0:
        return {"count": k, "n_bins": n, "fraction": None, "ci_low": None, "ci_high": None}
    p = k / n
    denom = 1.0 + z * z / n
    centre = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n + z * z / (4.0 * n * n)) / denom
    return {"count": k, "n_bins": n, "fraction": round(p, 6),
            "ci_low": round(max(0.0, centre - half), 6),
            "ci_high": round(min(1.0, centre + half), 6)}


def sep_arcsec(ra1, dec1, ra2, dec2):
    """Vectorised great-circle separation in arcsec (arrays)."""
    import numpy as np
    d2r = math.pi / 180.0
    a = np.radians(ra1); b = np.radians(dec1)
    c = np.radians(ra2); d = np.radians(dec2)
    cosang = np.sin(b) * np.sin(d) + np.cos(b) * np.cos(d) * np.cos(a - c)
    return np.degrees(np.arccos(np.clip(cosang, -1.0, 1.0))) * 3600.0


def main() -> int:
    import numpy as np

    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    jobs = man["jobs"]

    tracks = {p.name: p for p in G.track_files()}
    groups = defaultdict(list)
    for label, rec in jobs.items():
        groups[base_label(label)].append(rec)

    cone_cache: dict[str, list[tuple[float, float]]] = {}
    group_reports = {}
    totals = defaultdict(int)
    unmatched_adql = []
    integrity_failures = []
    cone_index_seen = defaultdict(set)   # group -> set of verified cone indices
    pooled_nearest = {"stream_track": [], "field_control": []}
    csv_header_seen: list[str] = []
    sampled_totals = {}

    for group, recs in sorted(groups.items()):
        is_field = bool(recs[0].get("field_control"))
        if is_field:
            cones = [(recs[0]["ra"], recs[0]["dec"])]
            sampled_totals[group] = 1
        else:
            tf = recs[0].get("track_file")
            path = tracks.get(tf)
            if path is None:
                integrity_failures.append({"group": group, "kind": "track_file_missing",
                                           "track_file": tf})
                continue
            cones = cone_cache.setdefault(group, G.sample_nodes(G.read_track(path), G.CONES_PER_JOB))
            sampled_totals[group] = len(cones)

        gfiles = []
        verified_slices = []
        cap_hits = 0          # jobs whose row count equals the anonymous outputLimit
        for rec in sorted(recs, key=lambda r: r["label"]):
            if rec.get("phase") != "COMPLETED":
                continue
            path = file_for(rec)
            if not path.exists():
                integrity_failures.append({"group": group, "label": rec["label"],
                                           "kind": "csv_missing", "path": str(path)})
                continue
            body = path.read_bytes()
            n = hashlib.md5(body).hexdigest()
            if len(body) != int(rec.get("bytes") or -1):
                integrity_failures.append({"group": group, "label": rec["label"],
                                           "kind": "byte_mismatch",
                                           "disk": len(body), "manifest": rec.get("bytes")})
            if n != rec.get("md5"):
                integrity_failures.append({"group": group, "label": rec["label"],
                                           "kind": "md5_mismatch",
                                           "disk": n, "manifest": rec.get("md5")})
            rows_count = body.count(b"\n") - 1
            if rows_count != int(rec.get("rows") or 0):
                integrity_failures.append({"group": group, "label": rec["label"],
                                           "kind": "row_mismatch",
                                           "disk": rows_count, "manifest": rec.get("rows")})
            if rows_count >= int(man.get("maxrec") or 10**9):
                # the anonymous TAP outputLimit truncates the cone: the CSV is a
                # censored count, not the true number of qualifying sources
                cap_hits += 1
            # strong ADQL reproducibility: which cone slice is this file?
            ncone = int(rec.get("n_cones") or 1)
            radius = float(rec.get("cone_radius_deg") or man["cone_radius_deg"])
            hits = []
            for start in range(0, max(1, len(cones) - ncone + 1)):
                sl = cones[start:start + ncone]
                if len(sl) != ncone:
                    continue
                if sha256(G.build_query(sl, radius)) == rec.get("adql_sha256"):
                    hits.append((start, start + ncone))
            if not hits:
                unmatched_adql.append({"group": group, "label": rec["label"],
                                       "n_cones": ncone, "radius": radius,
                                       "adql_sha256": rec.get("adql_sha256")})
            else:
                verified_slices.append((rec["label"], hits[0][0], hits[0][1], radius))
                for i in range(hits[0][0], hits[0][1]):
                    cone_index_seen[group].add(i)
            gfiles.append((rec["label"], path))

        # data side
        if gfiles and not csv_header_seen:
            with open(gfiles[0][1], encoding="utf-8", errors="replace") as _fh:
                csv_header_seen = next(csv.reader(_fh))
        sids, ras, decs, ruwes, mags, sols, rvs, pms = [], [], [], [], [], [], [], []
        seen_sid = set()
        dup = 0
        for label, path in gfiles:
            for sid, ra, dec, ruwe, mag, sol, rv, pmerr in read_csv_rows(path):
                if sid in seen_sid:
                    dup += 1
                else:
                    seen_sid.add(sid)
                sids.append(sid); ras.append(ra); decs.append(dec)
                ruwes.append(ruwe); mags.append(mag)
                rvs.append(rv); pms.append(pmerr)
                if sol:
                    sols.append(sol)
        ra = np.asarray(ras, dtype=float); dec = np.asarray(decs, dtype=float)
        distinct_solutions = sorted(set(sols))
        ru_ok = [r for r in ruwes if r is not None]
        mag_ok = [m for m in mags if m is not None]

        # yield at cone centres
        nearest, bins = [], {b: 0 for b in ARC_BINS}
        covered = 0
        for i, (clon, clat) in enumerate(cones):
            if i not in cone_index_seen[group]:
                continue
            covered += 1
            if ra.size == 0:
                nearest.append(None)
                continue
            s = sep_arcsec(clon, clat, ra, dec)
            j = int(np.argmin(s)); best = float(s[j])
            nearest.append(best)
            for b in ARC_BINS:
                if best <= b:
                    bins[b] += 1
        nn = [x for x in nearest if x is not None]
        group_reports[group] = {
            "kind": "field_control" if is_field else "stream_track",
            "sampled_cones": len(cones),
            "covered_cones": covered,
            "coverage_fraction": round(covered / max(1, len(cones)), 4),
            "jobs_completed": sum(1 for r in recs if r.get("phase") == "COMPLETED"),
            "jobs_aborted": sum(1 for r in recs if r.get("phase") not in (None, "COMPLETED")),
            "files": [{"label": l, "file": str(p.relative_to(REPO)),
                       "bytes": p.stat().st_size} for l, p in gfiles],
            "rows_raw": len(sids),
            "rows_duplicate_source_id": dup,
            "rows_distinct_source_id": len(seen_sid),
            "solution_ids": {"n_records": len(sols), "distinct": len(distinct_solutions),
                             "values": distinct_solutions[:5]},
            "kinematics": {
                "rows_counted_incl_duplicates": len(sids),
                "radial_velocity_non_null": sum(1 for x in rvs if x is not None),
                "radial_velocity_fraction": round(
                    sum(1 for x in rvs if x is not None) / max(1, len(sids)), 4),
                "proper_motion_error_non_null": sum(1 for x in pms if x is not None),
                "proper_motion_fraction": round(
                    sum(1 for x in pms if x is not None) / max(1, len(sids)), 4),
            },
            "ruwe": {"n": len(ru_ok),
                     "median": round(statistics.median(ru_ok), 4) if ru_ok else None,
                     "max": round(max(ru_ok), 4) if ru_ok else None},
            "phot_g_mean_mag": {"n": len(mag_ok),
                                "median": round(statistics.median(mag_ok), 3) if mag_ok else None,
                                "max": round(max(mag_ok), 3) if mag_ok else None},
            "cone_centre_nearest_gaia_arcsec": {
                "n": len(nn),
                "median": round(statistics.median(nn), 4) if nn else None,
                "mean": round(statistics.fmean(nn), 4) if nn else None,
                "max": round(max(nn), 4) if nn else None},
            "match_fraction_at_arcsec": {str(b): round(bins[b] / max(1, covered), 4)
                                          for b in ARC_BINS},
            "match_count_at_arcsec": {str(b): bins[b] for b in ARC_BINS},
            "jobs_at_output_cap": cap_hits,
            "search_area_deg2": round(sum((e - s) * math.pi * r * r
                                          for _, s, e, r in verified_slices), 6),
            "cone_radii_deg_used": sorted({r for _, _, _, r in verified_slices}),
        }
        totals["rows_raw"] += len(sids)
        pooled_nearest["field_control" if is_field else "stream_track"].extend(nn)
        totals["rows_distinct_source_id"] += len(seen_sid)
        totals["rows_duplicate"] += dup
        totals["bytes"] += sum(f["bytes"] for f in group_reports[group]["files"])
        totals["files"] += len(gfiles)
        totals["sampled_cones"] += len(cones)
        totals["covered_cones"] += covered

    streams = {k: v for k, v in group_reports.items() if v["kind"] == "stream_track"}
    fields = {k: v for k, v in group_reports.items() if v["kind"] == "field_control"}

    # ---- field-control design: reproducible? and how far from ANY track node? ----
    sampled_all = []
    for _p in G.track_files():
        sampled_all.extend(G.sample_nodes(G.read_track(_p), G.CONES_PER_JOB))
    field_recs = {k: v for k, v in jobs.items() if v.get("field_control")}
    delivered_idx = []
    for k in field_recs:
        base = k.split("#")[0]
        if base.startswith("field_"):
            try:
                delivered_idx.append(int(base.split("_")[1]))
            except ValueError:
                continue
    n_delivered_fields = (max(delivered_idx) + 1) if delivered_idx else 0
    # rebuild the seeded sequence out to however many controls were actually
    # delivered, so a grown null sample is checked against the same seed rather
    # than against the fetcher's default constant
    rebuilt = G.field_positions(sampled_all, max(n_delivered_fields, G.FIELD_CONES),
                                G.FIELD_SEED)
    design_rows = []
    for i, (ra, dec) in enumerate(rebuilt):
        key = f"field_{i:02d}"
        rec = field_recs.get(key)
        design_rows.append({"label": key,
                            "rebuilt_ra": round(ra, 6), "rebuilt_dec": round(dec, 6),
                            "manifest_ra": rec.get("ra") if rec else None,
                            "manifest_dec": rec.get("dec") if rec else None,
                            "position_matches_manifest": bool(
                                rec and abs(rec.get("ra", -1) - ra) < 1e-6
                                and abs(rec.get("dec", -1) - dec) < 1e-6)})
    # every vendored track node, not just the sampled cones
    all_nodes = []
    for _p in G.track_files():
        for _r in G.read_track(_p):
            try:
                all_nodes.append((float(_r["ra"]), float(_r["dec"])))
            except (KeyError, ValueError, TypeError):
                continue
    node_ra = np.asarray([x[0] for x in all_nodes], dtype=float)
    node_dec = np.asarray([x[1] for x in all_nodes], dtype=float)
    design_sep = []
    for row in design_rows:
        s = sep_arcsec(row["rebuilt_ra"], row["rebuilt_dec"], node_ra, node_dec)
        design_sep.append(round(float(np.min(s)) / 3600.0, 4))
    field_design = {
        "n_fields": len(rebuilt),
        "n_field_jobs_in_manifest": len(field_recs),
        "n_fields_delivered": n_delivered_fields,
        "fetcher_default_field_cones": G.FIELD_CONES,
        "seed": G.FIELD_SEED,
        "min_track_sep_declared_deg": G.FIELD_MIN_TRACK_SEP_DEG,
        "positions_reproducible_from_source": sum(1 for r in design_rows
                                                  if r["position_matches_manifest"]),
        "cone_radius_used_deg": 0.2,
        "nearest_vendored_track_node_deg": {
            "n_vendored_track_nodes": len(all_nodes),
            "min": min(design_sep) if design_sep else None,
            "median": round(statistics.median(design_sep), 4) if design_sep else None,
            "max": max(design_sep) if design_sep else None},
        "per_field": [{**r, "nearest_track_node_deg": d} for r, d in zip(design_rows, design_sep)],
        "caveat": "the fetcher enforces the 2-degree separation against the 4,960 SAMPLED "
                  "cone positions, not against every vendored track node; the "
                  "nearest_vendored_track_node_deg numbers above audit the real separation",
    }

    def agg(d, key):
        vals = [v[key] for v in d.values() if v[key] is not None]
        return None if not vals else round(statistics.fmean(vals), 4)

    def pooled_stats(vals):
        """Quantiles of the pooled per-cone nearest-source separations."""
        vals = sorted(v for v in vals if v is not None)
        if not vals:
            return None
        def q(p):
            return round(vals[min(len(vals) - 1, int(p * len(vals)))], 4)
        return {"n": len(vals), "median": q(0.5), "p90": q(0.90), "p99": q(0.99),
                "max": round(vals[-1], 4)}

    n_stream_cones = max(1, sum(v["covered_cones"] for v in streams.values()))
    n_field_cones = max(1, sum(v["covered_cones"] for v in fields.values()))
    kin_rows = sum(v["kinematics"]["rows_counted_incl_duplicates"] for v in streams.values())
    kin_rv = sum(v["kinematics"]["radial_velocity_non_null"] for v in streams.values())
    kin_pm = sum(v["kinematics"]["proper_motion_error_non_null"] for v in streams.values())

    report = {
        "_meta": {
            "seed_note": "deterministic audit: no sampler, no RNG of its own, no fitted "
                         "quantity, no credible interval required; reads the TAP CSVs and "
                         "the fetcher's own deterministic cone construction",
            "generated_utc": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
            "manifest": str(MANIFEST.relative_to(REPO)),
            "tap_base": man.get("tap_base"),
            "cone_radius_deg_initial_pass": 0.2,
            "cone_retry_radii_deg": sorted({float(r.get("cone_radius_deg") or 0)
                                            for recs in groups.values() for r in recs}),
            "field_seed": man.get("field_seed"),
            "field_min_abs_b_deg": man.get("field_min_abs_b"),
            "field_min_track_sep_deg": man.get("field_min_track_sep_deg"),
            "adql_reproducibility_method": "rebuild cones with the fetcher's sample_nodes + "
                                           "build_query and match the stored adql_sha256; a match "
                                           "also identifies the cone slice each CSV covers",
            "adql_head_note": "the stored 220-char adql_head is a weak consistency print only; "
                              "the SHA-256 match against the rebuilt query is the strong check",
            "metric_caveat": "the centre-match fractions measure how close the nearest qualifying "
                             "Gaia source sits to a sampled TRACK NODE and are meaningful for the "
                             "stream tracks only; a field-control cone is deliberately full of field "
                             "sources, so its useful statistic is sources-per-cone, not a centre match",
            "deterministic_note": "deterministic re-derivation: no sampler, no fit, no bootstrap. "
                                  "Cone positions come from a fixed stride over vendored track nodes "
                                  "(no RNG); the only random numbers in the pipeline are the "
                                  "field-control placements, seeded with the value recorded in "
                                  "field_control_design.seed. The intervals printed for the match "
                                  "fractions and the kinematics coverage are Wilson binomial intervals "
                                  "over the sampled cones / rows - a finite-sample width, not a "
                                  "posterior credible interval.",
        },
        "totals": {
            "stream_tracks": len(streams),
            "field_controls": len(fields),
            "sampled_stream_cones": sum(v["sampled_cones"] for v in streams.values()),
            "covered_stream_cones": sum(v["covered_cones"] for v in streams.values()),
            "stream_coverage_fraction": round(sum(v["covered_cones"] for v in streams.values())
                                              / max(1, sum(v["sampled_cones"] for v in streams.values())), 4),
            "files": totals["files"],
            "bytes_on_disk": totals["bytes"],
            "rows_raw": totals["rows_raw"],
            "rows_distinct_source_id": totals["rows_distinct_source_id"],
            "rows_duplicate_source_id": totals["rows_duplicate"],
            "stream_cones_matched_at_arcsec": {
                str(b): sum(v["match_count_at_arcsec"][str(b)] for v in streams.values())
                for b in ARC_BINS},
            "stream_pooled_cone_match_fraction_at_arcsec": {
                str(b): round(sum(v["match_count_at_arcsec"][str(b)] for v in streams.values())
                              / n_stream_cones, 4) for b in ARC_BINS},
            "stream_pooled_cone_match_fraction_wilson95_at_arcsec": {
                str(b): wilson_interval(sum(v["match_count_at_arcsec"][str(b)] for v in streams.values()),
                                        n_stream_cones) for b in ARC_BINS},
            "stream_kinematics_coverage_wilson95": {
                str(k2): wilson_interval(v, kin_rows) for k2, v in
                (("radial_velocity", kin_rv), ("proper_motion", kin_pm))},
            "field_control_nearest_gaia_source_within_arcsec_fraction": {
                str(b): round(sum(v["match_count_at_arcsec"][str(b)] for v in fields.values())
                              / n_field_cones, 4) for b in ARC_BINS},
            "stream_kinematics_coverage": {
                "rows": sum(v["kinematics"]["rows_counted_incl_duplicates"] for v in streams.values()),
                "radial_velocity_non_null": sum(v["kinematics"]["radial_velocity_non_null"]
                                                for v in streams.values()),
                "proper_motion_error_non_null": sum(v["kinematics"]["proper_motion_error_non_null"]
                                                    for v in streams.values()),
            },
            "stream_cone_nearest_gaia_arcsec_pooled": pooled_stats(pooled_nearest["stream_track"]),
            "field_cone_nearest_gaia_source_arcsec_pooled": pooled_stats(pooled_nearest["field_control"]),
            "sources_per_covered_stream_cone": round(
                sum(v["rows_distinct_source_id"] for v in streams.values()) / n_stream_cones, 2),
            "sources_per_field_control_cone": round(
                sum(v["rows_distinct_source_id"] for v in fields.values()) / n_field_cones, 2),
            # area-normalised density: the stream cones and the field cones do NOT
            # share a search radius (0.2 deg parents vs 0.06 deg recovery children),
            # so sources-per-cone is not a fair stream-vs-null comparison. Per square
            # degree it is.
            "search_area_stream_deg2": round(sum(v["search_area_deg2"] for v in streams.values()), 3),
            "search_area_field_deg2": round(sum(v["search_area_deg2"] for v in fields.values()), 3),
            "sources_per_deg2_stream_pooled": round(
                sum(v["rows_distinct_source_id"] for v in streams.values())
                / max(1e-9, sum(v["search_area_deg2"] for v in streams.values())), 2),
            "sources_per_deg2_field_pooled": round(
                sum(v["rows_distinct_source_id"] for v in fields.values())
                / max(1e-9, sum(v["search_area_deg2"] for v in fields.values())), 2),
            "sources_per_deg2_stream_median_per_group": (
                round(statistics.median([v["rows_distinct_source_id"] / v["search_area_deg2"]
                                         for v in streams.values() if v["search_area_deg2"] > 0]), 2)
                if any(v["search_area_deg2"] > 0 for v in streams.values()) else None),
            "sources_per_deg2_field_median_per_group": (
                round(statistics.median([v["rows_distinct_source_id"] / v["search_area_deg2"]
                                         for v in fields.values() if v["search_area_deg2"] > 0]), 2)
                if any(v["search_area_deg2"] > 0 for v in fields.values()) else None),
            "jobs_at_output_cap": {
                "stream": sum(v["jobs_at_output_cap"] for v in streams.values()),
                "field": sum(v["jobs_at_output_cap"] for v in fields.values()),
                "note": "a job at the anonymous outputLimit is a CENSORED cone count; its "
                        "sources-per-deg2 is a lower bound, not a measurement",
            },
            "csv_columns": csv_header_seen,
            "distinct_solution_ids": sorted({s for v in group_reports.values()
                                             for s in v["solution_ids"]["values"]}),
        },
        "field_control_design": field_design,
        "integrity_failures": integrity_failures,
        "adql_unmatched": unmatched_adql,
        "stream_groups": streams,
        "field_groups": fields,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"stream tracks: {report['totals']['stream_tracks']} "
          f"field controls: {report['totals']['field_controls']}")
    print(f"sampled cones: {report['totals']['sampled_stream_cones']} "
          f"covered: {report['totals']['covered_stream_cones']} "
          f"({report['totals']['stream_coverage_fraction']})")
    print(f"files: {report['totals']['files']} bytes: {report['totals']['bytes_on_disk']:,}")
    print(f"rows raw: {report['totals']['rows_raw']:,} distinct: "
          f"{report['totals']['rows_distinct_source_id']:,} duplicate: "
          f"{report['totals']['rows_duplicate_source_id']:,}")
    print(f"integrity failures: {len(integrity_failures)}  adql unmatched: {len(unmatched_adql)}")
    print("cone -> nearest Gaia source (arcsec, pooled over cones):",
          report["totals"]["stream_cone_nearest_gaia_arcsec_pooled"])
    print("stream cone match fractions:",
          report["totals"]["stream_pooled_cone_match_fraction_at_arcsec"])
    print("sources per cone: stream",
          report["totals"]["sources_per_covered_stream_cone"],
          "field control", report["totals"]["sources_per_field_control_cone"])
    t = report["totals"]
    print(f"area-normalised: searched {t['search_area_stream_deg2']:.2f} deg2 (stream) / "
          f"{t['search_area_field_deg2']:.2f} deg2 (field); sources per deg2 stream "
          f"{t['sources_per_deg2_stream_pooled']} (median per track "
          f"{t['sources_per_deg2_stream_median_per_group']}), field control "
          f"{t['sources_per_deg2_field_pooled']} (median per control "
          f"{t['sources_per_deg2_field_median_per_group']})")
    print(f"jobs censored by the TAP outputLimit: stream "
          f"{t['jobs_at_output_cap']['stream']}, field {t['jobs_at_output_cap']['field']}")
    kc = report["totals"]["stream_kinematics_coverage"]
    print(f"kinematics in stream rows: radial velocity {kc['radial_velocity_non_null']:,}/"
          f"{kc['rows']:,}, proper motion {kc['proper_motion_error_non_null']:,}/{kc['rows']:,}")
    fd = field_design["nearest_vendored_track_node_deg"]
    print(f"field design: positions reproducible "
          f"{field_design['positions_reproducible_from_source']}/{field_design['n_fields']}, "
          f"nearest vendored track node deg min {fd['min']} median {fd['median']} "
          f"(nodes checked {fd['n_vendored_track_nodes']})")
    for g, v in sorted(streams.items()):
        if v["match_count_at_arcsec"]["5.0"]:
            print(f"  {g}: cones {v['covered_cones']}/{v['sampled_cones']} rows {v['rows_distinct_source_id']:,} "
                  f"<=5as {v['match_count_at_arcsec']['5.0']} "
                  f"median nearest {v['cone_centre_nearest_gaia_arcsec']['median']}")
    for g, v in sorted(fields.items()):
        print(f"  {g}: rows {v['rows_distinct_source_id']:,} <=5as "
              f"{v['match_count_at_arcsec']['5.0']} ruwe max {v['ruwe']['max']} "
              f"mag max {v['phot_g_mean_mag']['max']}")
    print(f"wrote {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
