"""Fetch Gaia DR4 measurements for the PUBLISHED Wayfinding stream member stars.

Why this exists: the delivered 466-cone corpus (galstreams track nodes + field controls)
contains only 7 of the 2,242 Wayfinding members (scripts/crossmatch_wayfinding_members_to_gaia_cones.py),
so a member-based stream channel cannot reuse it. The members carry Gaia DR4 `source_id`s,
so the correct retrieval is a primary-key lookup on those ids.

Deliberate choice: NO quality cuts in the query. `CUTS` (ruwe < 1.4, G < 20) is what the cone
corpus applies; here we want the full set so the survival rate of those cuts becomes a
measured number instead of an assumption.

Deterministic: ids sorted, fixed batch size, ADQL hashes recorded, idempotent re-runs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_gaia_stream_field_cones as F  # noqa: E402  (reuses submit/poll/fetch_csv/COLUMNS)

MEMBERS = ROOT / "v0.3-prelim/data/external/wayfinding_ferguson2026/stream_candidate_members.parquet"
OUT_DIR = ROOT / "v0.3-prelim/data/external/gaia_dr4/members"
MANIFEST = ROOT / "scripts/gaia_dr4_wayfinding_members_manifest.json"
BATCH = 400


def md5(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def adql(ids: list[int]) -> str:
    cols = ", ".join(f"g.{c}" for c in F.COLUMNS)
    return (f"SELECT {cols} FROM gaiadr4.gaia_source AS g WHERE source_id IN "
            f"({', '.join(str(i) for i in ids)})")


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"_meta": {"created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                      "members_file": str(MEMBERS),
                      "query_policy": "no quality cuts: ruwe/G survival must be measurable",
                      "batch_size": BATCH,
                      "maxrec": F.MAXREC,
                      "columns": F.COLUMNS},
            "jobs": {}}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--batch-size", type=int, default=BATCH)
    args = ap.parse_args()

    ids = sorted(int(x) for x in pq.read_table(MEMBERS, columns=["gaia_source_id"]).to_pydict()["gaia_source_id"])
    if not ids:
        print("no member ids")
        return 2
    batches = [ids[i:i + args.batch_size] for i in range(0, len(ids), args.batch_size)]
    print(f"members={len(ids)} batches={len(batches)} size={args.batch_size}", flush=True)

    man = load_manifest()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    n_ok = n_err = n_skip = 0
    for bi, batch in enumerate(batches, start=1):
        label = f"members_{bi:02d}"
        query = adql(batch)
        h = hashlib.sha256(query.encode("utf-8")).hexdigest()
        rec = man["jobs"].get(label, {})
        csv_path = OUT_DIR / f"{label}.csv"
        if rec.get("phase") == "COMPLETED" and csv_path.exists() and rec.get("md5") == md5(csv_path.read_bytes()):
            print(f"[{label}] skip (delivered {rec['rows']} rows, md5 matches)", flush=True)
            n_skip += 1
            continue
        if args.dry_run:
            print(f"[{label}] n_ids={len(batch)} sha256={h[:16]} chars={len(query)}", flush=True)
            continue

        job = F.submit(query, f"sidm-wayfinding-members-{bi}")
        if not job:
            print(f"[{label}] submit FAILED", flush=True)
            man["jobs"][label] = {"phase": "SUBMIT_FAILED", "n_ids": len(batch), "adql_sha256": h}
            n_err += 1
            continue
        phase, msg, secs = F.poll(job)
        print(f"[{label}] job={job.split('/')[-1]} phase={phase} {secs:.0f}s {msg[:120]}", flush=True)
        rec = {"phase": phase, "job_url": job, "n_ids": len(batch), "adql_sha256": h,
               "poll_s": round(secs, 1), "error": msg,
               "submitted_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        if phase == "COMPLETED":
            body = F.fetch_csv(job)
            if body is None:
                rec["phase"] = "RESULTS_FETCH_FAILED"
                n_err += 1
            else:
                csv_path.write_bytes(body)
                nrows = body.count(b"\n") - 1
                rec.update({"csv_path": str(csv_path.relative_to(ROOT)), "bytes": len(body),
                            "md5": md5(body), "rows_delivered": nrows,
                            "ids_requested": len(batch), "truncated": nrows >= F.MAXREC})
                print(f"[{label}] rows={nrows}/{len(batch)} bytes={len(body)} md5={rec['md5'][:12]}", flush=True)
                n_ok += 1
        else:
            n_err += 1
        man["jobs"][label] = rec
        MANIFEST.write_text(json.dumps(man, indent=1), encoding="utf-8")
        time.sleep(2)

    MANIFEST.write_text(json.dumps(man, indent=1), encoding="utf-8")
    done = [r for r in man["jobs"].values() if r.get("phase") == "COMPLETED"]
    got_ids = set()
    for r in done:
        p = ROOT / r["csv_path"]
        with open(p, encoding="utf-8", errors="replace") as fh:
            next(fh, None)
            for line in fh:
                tok = line.split(",", 1)[0]
                if tok.isdigit():
                    got_ids.add(int(tok))
    print(f"jobs ok={n_ok} err={n_err} skip={n_skip} total_records={len(man['jobs'])}")
    print(f"resolved in DR4: {len(got_ids)}/{len(ids)} ({100*len(got_ids)/len(ids):.2f}%)")
    print(f"manifest {MANIFEST}")
    print("FETCH_MEMBERS_DONE exit=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
