#!/usr/bin/env python3
"""Gaia DR4 pull for the stream/substructure channel (2026-12-29 scope switch).

WHAT THIS DOES
  1. stream cones  — for each vendored galstreams track, run ONE Gaia DR4 query
     around nodes sampled along the track, returning real astrometry
     (parallax + proper motion + radial velocity) for the stars sitting on the
     track.  This is the "kinematics rescue" the project's own scaffold
     (v0.3-prelim/code/t95_v11_gaia_cross_match.py, STATUS: SCAFFOLD) wanted:
     galstreams track nodes carry no usable proper motion or radial velocity for
     optically discovered streams, so the stream's kinematics were unavailable.
  2. field cones   — matched blank-position cones (deterministic seed, far from
     every track) giving the field-star null distribution the stream channel's
     statistics need.

WHY THIS SHAPE (all measured on this host, 2026-12-29)
  * Anonymous ESAC TAP rejects synchronous queries (HTTP 503 "synchronous job
    rejected"), so every query is an asynchronous job.
  * Uploaded-table / q3c cross-matches always abort: "Maximum execution time
    (60 s) reached" or "canceling statement due to user request" (56-59 s), no
    matter what EXECUTIONTIME is requested.
  * A plain OR of CONTAINS(POINT(...), CIRCLE(...)) predicates works: 120
    circles complete in ~6 s, 500 in 11-19 s, and 1000+ fail with "insufficient
    memory reserved for statement".  So <= 500 circles per job is the ceiling
    and 40 cones per track is used here.
  * Results must be fetched as  GET {async}/{job}/results/result?phase=1
    (the conventional /async?REQUEST=exec&jobId=... form intermittently returns
    the job document instead of the CSV).
  * Control test: 200 coordinates taken from a verified Gaia DR4 export are
    recovered 200/200 with median offset 0.000 arcsec, so the query shape and
    the retrieval path are both proven.

NOTES ON SCOPE
  * Vendored galstreams files (v0.3-prelim/data/external_data/galstreams/tracks)
    are TRACK NODES (ra, dec, distance, pm_ra_cosdec, pm_dec, radial_velocity),
    not member stars, and upstream cmateu/galstreams ships no member tables.
    This script therefore does not "refresh members": it measures the real Gaia
    population along each track.
  * Bulk CSVs land in the gitignored tree
    v0.3-prelim/data/external/gaia_dr4/; the manifest is written there too and
    this script is tracked (tooling must never live in a gitignored directory).

USAGE
  scripts/fetch_gaia_stream_field_cones.py [--mode all|streams|field]
      [--limit N] [--nodes K] [--radius DEG] [--retries R] [--dry-run]
  Resumable: an existing CSV whose size and md5 match the manifest is skipped.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TAP = "https://gea.esac.esa.int/tap-server/tap"
ASYNC = TAP + "/async"
USER_AGENT = "sidm-composite-dm-mediator/1.0 (project data intake)"

REPO = Path(__file__).resolve().parents[1]
TRACK_DIR = REPO / "v0.3-prelim" / "data" / "external_data" / "galstreams" / "tracks"
OUT_DIR = REPO / "v0.3-prelim" / "data" / "external" / "gaia_dr4"
STREAM_DIR = OUT_DIR / "stream_cones"
FIELD_DIR = OUT_DIR / "field_cones"
# The manifest is the reproducible record and must be TRACKED, so it lives in
# scripts/ next to this fetcher (gitignored data directories must never hold
# the only copy of tooling or provenance - finding F41).
MANIFEST = REPO / "scripts" / "gaia_dr4_cone_manifest.json"

COLUMNS = ["source_id", "ra", "dec", "ra_error", "dec_error",
           "parallax", "parallax_error", "parallax_over_error",
           "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe",
           "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag",
           "radial_velocity", "radial_velocity_error", "solution_id"]
CUTS = "g.ruwe < 1.4 AND g.phot_g_mean_mag < 20.0"
MAXREC = 50000
CONES_PER_JOB = 40
CONE_RADIUS_DEG = 0.2
FIELD_CONES = 20
FIELD_MIN_TRACK_SEP_DEG = 2.0
FIELD_SEED = 20261229
FIELD_MIN_ABS_B = 20.0          # galactic latitude floor for control fields
MAX_CIRCLES_HARD_CAP = 500


# ---------------------------------------------------------------------------
# tiny HTTP helpers
# ---------------------------------------------------------------------------
def http(url: str, data: bytes | None = None, timeout: int = 300):
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("User-Agent", USER_AGENT)
    if data:
        req.add_header("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except Exception as exc:                                  # noqa: BLE001
        return -1, str(exc).encode()


def submit(query: str, jobname: str, retries: int = 2) -> str | None:
    fields = {"REQUEST": "doAsyncJob", "VERSION": "1.1", "PHASE": "RUN", "JOBNAME": jobname,
              "QUERY": query, "FORMAT": "csv", "MAXREC": str(MAXREC), "EXECUTIONTIME": "3000"}
    for attempt in range(retries + 1):
        status, body = http(ASYNC, data=urllib.parse.urlencode(fields).encode())
        text = body.decode("utf-8", "replace")
        m = re.search(r"<uws:jobId[^>]*>\s*(?:<!\[CDATA\[)?\s*([^<\]\s]+)", text)
        if not m:
            m = re.search(r"(/async/([0-9a-f\-]{36}))", text)
        if status in (200, 201) and m:
            return m.group(2) if m.lastindex == 2 else m.group(1)
        time.sleep(4 * (attempt + 1))
    return None


def poll(job: str, budget_s: int = 420):
    started, doc, phase = time.time(), "", "?"
    while time.time() - started < budget_s:
        _, body = http(f"{ASYNC}/{job}")
        doc = body.decode("utf-8", "replace")
        m = re.search(r"<uws:phase>([^<]+)", doc)
        phase = m.group(1) if m else "?"
        if phase in ("COMPLETED", "ERROR", "ABORTED", "FAILED"):
            break
        time.sleep(3)
    err = re.search(r"<uws:message><!\[CDATA\[(.*?)\]\]></uws:message>", doc, re.S)
    return phase, (err.group(1).strip()[-160:] if err else ""), time.time() - started


def fetch_csv(job: str, tries: int = 6) -> bytes | None:
    for k in range(tries):
        status, body = http(f"{ASYNC}/{job}/results/result?phase=1")
        head = body[:64].decode("utf-8", "replace")
        if status == 200 and not head.startswith("<?xml") and not head.startswith("<html") \
                and "source_id" in head:
            return body
        time.sleep(4 + 3 * k)
    return None


# ---------------------------------------------------------------------------
# track / node handling
# ---------------------------------------------------------------------------
def track_files() -> list[Path]:
    return sorted(p for p in TRACK_DIR.glob("*.ecsv") if not p.name.endswith(".summary.ecsv"))


def read_track(path: Path) -> list[dict]:
    rows, header = [], None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            if header is None:
                header = [c.strip() for c in line.split(",")]
                continue
            parts = line.split(",")
            if len(parts) != len(header):
                continue
            rows.append(dict(zip(header, parts)))
    return rows


def node_kinematics_present(rows: list[dict]) -> bool:
    """True when a track already carries measured proper motion / radial velocity."""
    for r in rows[:200]:
        try:
            pmra = float(r.get("pm_ra_cosdec", "nan") or "nan")
            pmdec = float(r.get("pm_dec", "nan") or "nan")
        except ValueError:
            continue
        if pmra != 0.0 or pmdec != 0.0:
            return True
    return False


def sample_nodes(rows: list[dict], k: int) -> list[tuple[float, float]]:
    if not rows:
        return []
    step = max(1, len(rows) // k)
    out = []
    for i in range(0, len(rows), step):
        r = rows[i]
        try:
            out.append((float(r["ra"]), float(r["dec"])))
        except (KeyError, ValueError):
            continue
        if len(out) >= k:
            break
    return out


def build_query(cones: list[tuple[float, float]], radius: float) -> str:
    if len(cones) > MAX_CIRCLES_HARD_CAP:
        cones = cones[:MAX_CIRCLES_HARD_CAP]
    ors = " OR ".join(
        f"CONTAINS(POINT('ICRS', g.ra, g.dec), CIRCLE('ICRS', {ra}, {dec}, {radius})) = 1"
        for ra, dec in cones)
    cols = ", ".join(f"g.{c}" for c in COLUMNS)
    return (f"SELECT {cols} FROM gaiadr4.gaia_source AS g "
            f"WHERE ({ors}) AND {CUTS}")


# ---------------------------------------------------------------------------
# field control positions (deterministic, away from every track node)
# ---------------------------------------------------------------------------
def galactic_to_equatorial(l_deg: float, b_deg: float) -> tuple[float, float]:
    """North Galactic Pole conversion (J2000/ICRS), astropy-free."""
    l, b, ra_ngp, dec_ngp, l_cp = math.radians(l_deg), math.radians(b_deg), \
        math.radians(192.85948), math.radians(27.12825), math.radians(122.93192)
    sin_dec = math.sin(dec_ngp) * math.sin(b) + math.cos(dec_ngp) * math.cos(b) * math.cos(l_cp - l)
    dec = math.asin(max(-1.0, min(1.0, sin_dec)))
    y = math.cos(b) * math.sin(l_cp - l)
    x = math.cos(dec_ngp) * math.sin(b) - math.sin(dec_ngp) * math.cos(b) * math.cos(l_cp - l)
    ra = math.radians(ra_ngp) + math.atan2(y, x)
    return math.degrees(ra) % 360.0, math.degrees(dec)


def field_positions(all_nodes: list[tuple[float, float]], n: int, seed: int) -> list[tuple[float, float]]:
    import random
    rng = random.Random(seed)
    picked: list[tuple[float, float]] = []
    tries = 0
    while len(picked) < n and tries < 20000:
        tries += 1
        l = rng.uniform(0.0, 360.0)
        b = rng.choice([1.0, -1.0]) * rng.uniform(FIELD_MIN_ABS_B, 85.0)
        ra, dec = galactic_to_equatorial(l, b)
        if any(arcsec(ra, dec, nra, ndec) < FIELD_MIN_TRACK_SEP_DEG * 3600.0
               for nra, ndec in all_nodes):
            continue
        picked.append((round(ra, 6), round(dec, 6)))
    return picked


def arcsec(ra1: float, dec1: float, ra2: float, dec2: float) -> float:
    a, b = math.radians(dec1), math.radians(dec2)
    y = math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(math.radians(ra1 - ra2))
    return math.degrees(math.acos(max(-1.0, min(1.0, y)))) * 3600.0


# ---------------------------------------------------------------------------
# manifest / resume
# ---------------------------------------------------------------------------
def load_manifest() -> dict:
    if MANIFEST.exists():
        try:
            return json.loads(MANIFEST.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return {"generated_utc": None, "tap_base": TAP, "columns": COLUMNS, "cuts": CUTS,
            "maxrec": MAXREC, "cones_per_job": CONES_PER_JOB, "cone_radius_deg": CONE_RADIUS_DEG,
            "field_seed": FIELD_SEED, "field_min_abs_b_deg": FIELD_MIN_ABS_B,
            "field_min_track_sep_deg": FIELD_MIN_TRACK_SEP_DEG,
            "jobs": {}, "notes": "bulk CSVs are gitignored; this manifest is the reproducible record"}


def save_manifest(man: dict) -> None:
    man["generated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(man, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, MANIFEST)


def already_done(man: dict, label: str, path: Path) -> bool:
    entry = man["jobs"].get(label)
    if not entry or not path.exists():
        return False
    data = path.read_bytes()
    return (len(data) == entry.get("bytes")
            and hashlib.md5(data).hexdigest() == entry.get("md5"))


def run_one(man: dict, label: str, out_path: Path, cones: list[tuple[float, float]],
            radius: float, extra: dict) -> dict:
    query = build_query(cones, radius)
    job = submit(query, label[:60])
    rec = {"label": label, "n_cones": len(cones), "cone_radius_deg": radius,
           "adql_sha256": hashlib.sha256(query.encode()).hexdigest(),
           "adql_head": query[:220], "job_id": job,
           "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rec.update(extra)
    if not job:
        rec.update({"phase": "SUBMIT_FAILED", "rows": 0, "bytes": 0, "md5": None})
        print(f"  {label}: submit failed", flush=True)
    else:
        phase, message, elapsed = poll(job)
        rec.update({"phase": phase, "elapsed_s": round(elapsed, 1)})
        if message:
            rec["error"] = message
        body = fetch_csv(job) if phase == "COMPLETED" else None
        if body is None:
            rec.update({"rows": 0, "bytes": 0, "md5": None, "retrieve": "FAILED"})
            print(f"  {label}: phase={phase} {elapsed:.0f}s retrieve=FAILED {message}", flush=True)
        else:
            out_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = out_path.with_suffix(".csv.tmp")
            tmp.write_bytes(body)
            os.replace(tmp, out_path)
            rows = body.count(b"\n") - 1
            rec.update({"rows": max(rows, 0), "bytes": len(body),
                        "md5": hashlib.md5(body).hexdigest(),
                        "truncated": rows >= MAXREC})
            print(f"  {label}: phase={phase} {elapsed:.0f}s rows={rows} bytes={len(body)}", flush=True)
    man["jobs"][label] = rec
    save_manifest(man)
    return rec


def completed_part_cones(man: dict, label: str) -> int:
    """Total cones already delivered by COMPLETED '#part' children of `label`.

    Makes retry passes idempotent: a parent whose sub-jobs are done is not
    re-fetched, and a sub-job that already completed is not fetched twice
    (which would duplicate the same cone's rows on disk)."""
    total = 0
    for key, rec in man["jobs"].items():
        if key.startswith(label + "#part") and rec.get("phase") == "COMPLETED":
            total += int(rec.get("chunk_cones") or 0)
    return total


def run_chunks(man: dict, label: str, out_dir: Path, name: str,
               cones: list[tuple[float, float]], radius: float, chunk: int = 12,
               extra: dict | None = None) -> int:
    """Fallback for jobs the 60-second anonymous limit kills: split the same
    cones into small sub-jobs.  Returns 0 only if every sub-job completed."""
    fails = 0
    for i in range(0, len(cones), chunk):
        sub = cones[i:i + chunk]
        sub_label = f"{label}#part{i // chunk}"
        out_path = out_dir / f"{name}.part{i // chunk}.csv"
        prior = man["jobs"].get(sub_label)
        if prior and prior.get("phase") == "COMPLETED" and out_path.exists():
            print(f"  {sub_label}: already complete ({prior.get('rows')} rows), skipped",
                  flush=True)
            continue
        rec = run_one(man, sub_label, out_path, sub, radius,
                      dict(extra or {}, chunk_index=i // chunk, chunk_of=len(cones) // chunk + 1,
                           chunk_cones=len(sub), retry_after_abort=True))
        if rec.get("phase") != "COMPLETED":
            fails += 1
        time.sleep(1.0)
    return fails


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("all", "streams", "field"), default="all")
    ap.add_argument("--limit", type=int, default=0, help="only the first N tracks (smoke run)")
    ap.add_argument("--nodes", type=int, default=CONES_PER_JOB)
    ap.add_argument("--radius", type=float, default=CONE_RADIUS_DEG)
    ap.add_argument("--field-cones", type=int, default=FIELD_CONES)
    ap.add_argument("--sleep", type=float, default=2.0)
    ap.add_argument("--retry-aborted", action="store_true",
                    help="re-run only manifest jobs that did not complete, in sub-jobs "
                         "of --chunk cones (the anonymous TAP limit is ~60 s of DB time)")
    ap.add_argument("--chunk", type=int, default=12)
    ap.add_argument("--retry-radius", type=float, default=0.10)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not TRACK_DIR.exists():
        print(f"track directory missing: {TRACK_DIR}", file=sys.stderr)
        return 2

    files = track_files()
    if args.limit:
        files = files[:args.limit]
    man = load_manifest()
    man["cone_radius_deg"] = args.radius
    man["cones_per_job"] = args.nodes

    if args.retry_aborted:
        bad = [(lab, rec) for lab, rec in sorted(man["jobs"].items())
               if "#" not in lab and rec.get("phase") != "COMPLETED"]
        skipped_done = [lab for lab, rec in bad
                        if completed_part_cones(man, lab) >= int(rec.get("n_cones") or 0)]
        bad = [(lab, rec) for lab, rec in bad if lab not in skipped_done]
        if skipped_done:
            print(f"retry pass: {len(skipped_done)} aborted jobs already fully covered by "
                  f"completed sub-jobs, skipped", flush=True)
        print(f"retry pass: {len(bad)} jobs re-run in sub-jobs of {args.chunk} cones "
              f"at radius {args.retry_radius} deg", flush=True)
        fails = 0
        for lab, rec in bad:
            keep = ("track_file", "track_rows", "kinematics_present_in_source",
                    "field_control", "ra", "dec", "min_track_sep_deg")
            extra = {k: rec[k] for k in keep if k in rec}
            if rec.get("field_control"):
                cones, name, out_dir = [(rec["ra"], rec["dec"])], lab, FIELD_DIR
            else:
                path = TRACK_DIR / rec["track_file"]
                if not path.exists():
                    print(f"  {lab}: track file missing, skipped", flush=True)
                    fails += 1
                    continue
                cones = sample_nodes(read_track(path), CONES_PER_JOB)
                name = rec["track_file"].replace("track.st.", "").replace(".ecsv", "")
                out_dir = STREAM_DIR
            fails += run_chunks(man, lab, out_dir, name, cones, args.retry_radius, args.chunk, extra)
        save_manifest(man)
        print(f"retry pass done: {len(bad)} jobs attempted, {fails} sub-jobs still failing",
              flush=True)
        return 0 if fails == 0 else 1

    all_nodes: list[tuple[float, float]] = []
    plan: list[tuple[str, Path, list[tuple[float, float]], dict]] = []
    for path in files:
        rows = read_track(path)
        nodes = sample_nodes(rows, args.nodes)
        all_nodes.extend(nodes)
        name = path.name.replace("track.st.", "").replace(".ecsv", "")
        label = f"stream_{name}"[:80]
        plan.append((label, STREAM_DIR / f"{name}.csv", nodes,
                     {"track_file": path.name, "track_rows": len(rows),
                      "kinematics_present_in_source": node_kinematics_present(rows)}))

    if args.mode in ("all", "field"):
        for i, (ra, dec) in enumerate(field_positions(all_nodes, args.field_cones, FIELD_SEED)):
            plan.append((f"field_{i:02d}", FIELD_DIR / f"field_{i:02d}.csv", [(ra, dec)],
                         {"field_control": True, "ra": ra, "dec": dec,
                          "min_track_sep_deg": FIELD_MIN_TRACK_SEP_DEG}))

    print(f"plan: {len(plan)} jobs ({sum(len(c) for _, _, c, _ in plan)} cones) "
          f"radius={args.radius} deg maxrec={MAXREC}", flush=True)
    if args.dry_run:
        for label, _, cones, extra in plan[:12]:
            print(f"  {label}: {len(cones)} cones {extra.get('track_file', 'field')}")
        return 0

    started = time.time()
    n_rows = n_bytes = n_skip = n_fail = 0
    for label, out_path, cones, extra in plan:
        if not cones:
            continue
        if already_done(man, label, out_path):
            n_skip += 1
            continue
        if not extra.get("field_control") and completed_part_cones(man, label) >= len(cones):
            # the 60-second anonymous cap killed this parent earlier and a retry
            # pass already delivered every cone in sub-jobs -- do not fetch it twice
            print(f"  {label}: already covered by completed sub-jobs, skipped", flush=True)
            n_skip += 1
            continue
        rec = run_one(man, label, out_path, cones, args.radius, extra)
        n_rows += rec.get("rows", 0)
        n_bytes += rec.get("bytes", 0)
        if rec.get("phase") != "COMPLETED":
            n_fail += 1
        time.sleep(args.sleep)

    save_manifest(man)
    print(f"done: jobs={len(plan)} skipped={n_skip} failed={n_fail} rows={n_rows} "
          f"bytes={n_bytes} wall={time.time() - started:.0f}s manifest={MANIFEST}", flush=True)
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
