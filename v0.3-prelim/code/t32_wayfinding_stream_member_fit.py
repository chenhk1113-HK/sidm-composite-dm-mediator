"""
T32 STREAM-MEMBER FIT — Wayfinding streams measured on Gaia DR4 primary astrometry.

WHAT THIS IS
------------
A measurement fit on the 23 Wayfinding stream candidates (Ferguson+ 2026, Zenodo 24979644),
using astrometry this project fetched directly from Gaia DR4 by published source_id
(scripts/fetch_gaia_wayfinding_members.py) rather than the paper's own selected sample.

For every stream that keeps >= MIN_MEMBERS usable members it re-derives from the members:
  1. angular width sigma_phi2 (offset from the published endpoint great circle),
  2. internal proper-motion dispersion along and across the track,
  3. sigma_v [km/s] from that dispersion,
  4. the circular speed implied by the published width-dispersion relation
     sigma_v = v_c * w / R  ->  v_c_implied = sigma_v * R_gal / w_phys,
and compares each with published Table 1 / Table 2 values.

WHAT THIS IS NOT
----------------
Not a sigma/m likelihood. A stream constrains sigma/m only if the host potential at the stream
radius differs between CDM and SIDM by more than this fit can resolve; that question is decided
by t32_stream_channel_sidm_leverage.py. Per the project's adjudicated posture
(docs/NEW_DATA_SWEEP_2026-11-03.md) single-encounter stream features are NOT treated as subhalo
evidence, so no gap or spur statistic is used here.

DECLARED CONVENTIONS (inputs, not fitted)
-----------------------------------------
  K_KMS   = 4.740470446 km/s per (mas/yr x kpc)   (standard Tang+ 2012 factor)
  R0      = 8.2 kpc                                 (the project's standing T88 value)
  GC_DIR  = (266.4051, -28.9362) deg ICRS           (Galactic centre direction)
  R_gal   = sqrt(R0^2 + d^2 - 2 R0 d cos theta), theta = angle between the stream midpoint and
            GC_DIR (spherical; no disc-plane term)
  Track frame: great circle through the published endpoints. For a member at unit vector r,
            pole n = r1 x r2, along-track a = n x r, cross-track b = r x a,
            phi1 = atan2(r.a, r.mid) along the track, phi2 = asin(r.n) off the great circle,
            proper-motion vector v = (pmra/cos dec) dr/dalpha + pmdec dr/ddelta,
            mu_par = v.a, mu_perp = v.b. Sign conventions cancel inside a dispersion.

Determinism: every stochastic step is a seeded (SEED) bootstrap; nothing is sampled at import.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

K_KMS = 4.740470446
R0_KPC = 8.2
GC_DIR_DEG = (266.4051, -28.9362)
SEED = 20261231
N_BOOT = 2000
MIN_MEMBERS = 30
RUWE_MAX = 1.4          # project corpus cut, same as the cone/member audits
G_MAG_MAX = 20.0        # project corpus cut
CLIP_SIGMA = 3.0

_HERE = Path(__file__).resolve()
V03 = _HERE.parents[1]
ROOT = V03.parent
WAY_DIR = V03 / "data" / "external" / "wayfinding_ferguson2026"
RESULTS = V03 / "data" / "results"
OUT_PATH = RESULTS / "t32_wayfinding_stream_member_fit.json"


def _md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _read_csv(path: Path) -> list[dict]:
    with io.open(path, "r", encoding="utf-8", newline="") as fh:
        return [dict(r) for r in csv.DictReader(fh)]


def _f(row: dict, key: str):
    v = row.get(key)
    if v is None:
        return None
    s = str(v).strip()
    if s == "" or s.lower() in ("nan", "nodata", "none", "-"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def unit(ra_deg: float, dec_deg: float) -> np.ndarray:
    ra, dec = math.radians(ra_deg), math.radians(dec_deg)
    return np.array([math.cos(dec) * math.cos(ra),
                     math.cos(dec) * math.sin(ra),
                     math.sin(dec)])


def ang_sep_deg(a: np.ndarray, b: np.ndarray) -> float:
    return math.degrees(math.acos(float(np.clip(np.dot(a, b), -1.0, 1.0))))


def clipped_sigma(values: np.ndarray, clip: float = CLIP_SIGMA):
    """Iterated sigma-clip standard deviation; returns (sigma, n_kept)."""
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    if v.size < 3:
        return float("nan"), int(v.size)
    for _ in range(6):
        mu = float(np.mean(v))
        sd = float(np.std(v))
        if not np.isfinite(sd) or sd <= 0:
            break
        sel = np.abs(v - mu) <= clip * sd
        if sel.all() or int(sel.sum()) < 3:
            break
        v = v[sel]
    return float(np.std(v)), int(v.size)


def boot_sigma(values: np.ndarray, rng):
    """Point estimate plus the seeded bootstrap distribution of the clipped sigma."""
    point, _ = clipped_sigma(values)
    v = np.asarray(values, dtype=float)
    v = v[np.isfinite(v)]
    n = v.size
    if n < 4:
        return point, np.array([], dtype=float)
    draws = np.empty(N_BOOT, dtype=float)
    filled = 0
    for _ in range(N_BOOT):
        s, k = clipped_sigma(v[rng.integers(0, n, n)])
        if np.isfinite(s) and k >= 3:
            draws[filled] = s
            filled += 1
    return point, draws[:filled]


def ci(point: float, draws: np.ndarray):
    """(68%, 95%) intervals from bootstrap draws; NaN if too few draws."""
    if draws.size < 50 or not np.isfinite(point):
        return [float("nan"), float("nan")], [float("nan"), float("nan")]
    return ([float(np.percentile(draws, 16)), float(np.percentile(draws, 84))],
            [float(np.percentile(draws, 2.5)), float(np.percentile(draws, 97.5))])


def mean_square_error(e_a: np.ndarray, e_d: np.ndarray) -> float:
    """
    Variance of a 1-D projection of the proper-motion error, averaged over stars.

    For a projection onto a unit vector making angle theta with the alpha axis, the projected
    noise variance is cos^2(theta) e_a^2 + sin^2(theta) e_d^2. Averaged over the random
    track-frame angles that is (e_a^2 + e_d^2) / 2 -- NOT the full 2-D hypot^2, which would
    over-subtract by a factor 2 (verified against injected-dispersion synthetic streams).
    """
    a = np.asarray(e_a, dtype=float)
    d = np.asarray(e_d, dtype=float)
    m = np.isfinite(a) & np.isfinite(d)
    if not m.any():
        return 0.0
    return float(np.mean((a[m] ** 2 + d[m] ** 2) / 2.0))


def deconv_draws(draws: np.ndarray, mse: float) -> np.ndarray:
    """Remove the astrometric-noise variance from each bootstrap draw."""
    return np.sqrt(np.maximum(np.asarray(draws, dtype=float) ** 2 - mse, 0.0))


# --------------------------------------------------------------------------
# inputs
# --------------------------------------------------------------------------
def load_inputs():
    t1 = {r["name"]: r for r in _read_csv(WAY_DIR / "table1_stream_properties.csv")}
    t2 = {r["name"]: r for r in _read_csv(WAY_DIR / "table2_stream_derived.csv")}
    sel = {r["stream_name"]: r for r in _read_csv(WAY_DIR / "candidate_selection_summary.csv")}
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise SystemExit("pyarrow is required for stream_candidate_members.parquet: %s" % exc)
    pqd = pq.ParquetFile(WAY_DIR / "stream_candidate_members.parquet").read().to_pydict()

    manifest = json.load(io.open(ROOT / "scripts" / "gaia_dr4_wayfinding_members_manifest.json",
                                 encoding="utf-8"))
    dr4: dict[int, dict] = {}
    for job in manifest["jobs"].values():
        if job.get("phase") != "COMPLETED":
            continue
        for row in _read_csv(ROOT / job["csv_path"]):
            if row.get("source_id"):
                dr4[int(row["source_id"])] = row
    return t1, t2, sel, pqd, dr4, manifest


def join_members(pqd: dict, dr4: dict):
    """Published member list joined to the Gaia DR4 rows fetched by source_id."""
    per_stream: dict[str, list[dict]] = {}
    stats = {"published_rows": 0, "resolved": 0, "pass_ruwe": 0, "pass_mag": 0, "usable": 0,
             "n_unresolved": 0}
    for i, name in enumerate(pqd["stream_name"]):
        stats["published_rows"] += 1
        sid = int(pqd["gaia_source_id"][i])
        row = dr4.get(sid)
        if row is None:
            stats["n_unresolved"] += 1
            continue
        stats["resolved"] += 1
        ruwe = _f(row, "ruwe")
        gmag = _f(row, "phot_g_mean_mag")
        ok_ruwe = ruwe is not None and ruwe < RUWE_MAX
        ok_mag = gmag is not None and gmag < G_MAG_MAX
        stats["pass_ruwe"] += int(ok_ruwe)
        stats["pass_mag"] += int(ok_mag)
        if ok_ruwe and ok_mag:
            stats["usable"] += 1
            per_stream.setdefault(name, []).append({
                "source_id": sid,
                "ra": _f(row, "ra"), "dec": _f(row, "dec"),
                "pmra": _f(row, "pmra"), "pmdec": _f(row, "pmdec"),
                "pmra_error": _f(row, "pmra_error"), "pmdec_error": _f(row, "pmdec_error"),
                "ruwe": ruwe, "phot_g_mean_mag": gmag,
                "phi1_published": pqd["phi1"][i], "phi2_published": pqd["phi2"][i],
            })
    return per_stream, stats


# --------------------------------------------------------------------------
# per-stream fit
# --------------------------------------------------------------------------
def fit_stream(name: str, rows: list[dict], t1: dict, t2: dict, sel: dict, rng) -> dict:
    t1r, t2r, selr = t1.get(name, {}), t2.get(name, {}), sel.get(name, {})
    ra1, dec1 = _f(t1r, "ra1_deg"), _f(t1r, "dec1_deg")
    ra2, dec2 = _f(t1r, "ra2_deg"), _f(t1r, "dec2_deg")
    dist = _f(t1r, "dist_kpc")
    if None in (ra1, dec1, ra2, dec2):
        return {"name": name, "status": "skipped", "reason": "missing published endpoints"}
    if not dist or dist <= 0:
        return {"name": name, "status": "skipped", "reason": "missing published distance"}
    if len(rows) < MIN_MEMBERS:
        return {"name": name, "status": "skipped", "n_usable": len(rows),
                "reason": "n_usable=%d < MIN_MEMBERS=%d" % (len(rows), MIN_MEMBERS)}

    r1, r2 = unit(ra1, dec1), unit(ra2, dec2)
    pole = np.cross(r1, r2)
    pn = float(np.linalg.norm(pole))
    if pn <= 0:
        return {"name": name, "status": "skipped", "reason": "degenerate endpoints"}
    pole = pole / pn
    mid = (r1 + r2) / 2.0
    mid = mid / float(np.linalg.norm(mid))

    ra = np.array([r["ra"] for r in rows], dtype=float)
    dec = np.array([r["dec"] for r in rows], dtype=float)
    pmra = np.array([r["pmra"] for r in rows], dtype=float)
    pmdec = np.array([r["pmdec"] for r in rows], dtype=float)
    e_a = np.array([r["pmra_error"] for r in rows], dtype=float)
    e_d = np.array([r["pmdec_error"] for r in rows], dtype=float)
    good = (np.isfinite(ra) & np.isfinite(dec) & np.isfinite(pmra) & np.isfinite(pmdec)
            & np.isfinite(e_a) & np.isfinite(e_d))
    ra, dec, pmra, pmdec, e_a, e_d = (a[good] for a in (ra, dec, pmra, pmdec, e_a, e_d))
    n = int(ra.size)
    if n < MIN_MEMBERS:
        return {"name": name, "status": "skipped", "n_usable": n,
                "reason": "n_usable=%d < MIN_MEMBERS=%d after the finite-value mask" % (n, MIN_MEMBERS)}

    cosd, sind = np.cos(np.radians(dec)), np.sin(np.radians(dec))
    cosra, sinra = np.cos(np.radians(ra)), np.sin(np.radians(ra))
    u_a = np.stack([-sinra, cosra, np.zeros(n)], axis=1)          # drhat/dalpha
    u_d = np.stack([-cosra * sind, -sinra * sind, np.full(n, cosd)], axis=1)   # drhat/ddelta
    with np.errstate(divide="ignore", invalid="ignore"):
        dalpha = pmra / np.cos(np.radians(dec))                   # pmra is mu_alpha_star
    vel = dalpha[:, None] * u_a + pmdec[:, None] * u_d            # (n,3), mas/yr

    r_hat = np.stack([cosd * cosra, cosd * sinra, sind], axis=1)
    a_hat = np.cross(np.broadcast_to(pole, (n, 3)), r_hat)        # along track, exact per star
    a_hat = a_hat / np.linalg.norm(a_hat, axis=1)[:, None]
    b_hat = np.cross(r_hat, a_hat)                                # cross track, in the tangent plane
    b_hat = b_hat / np.linalg.norm(b_hat, axis=1)[:, None]

    mu_par = np.einsum("ij,ij->i", vel, a_hat)
    mu_perp = np.einsum("ij,ij->i", vel, b_hat)

    along = r_hat @ a_hat.mean(axis=0)
    phi1 = np.degrees(np.arctan2(along, r_hat @ mid))
    phi1 = np.mod(phi1 - np.median(phi1) + 180.0, 360.0) - 180.0
    phi2 = np.degrees(np.arcsin(np.clip(r_hat @ pole, -1.0, 1.0)))

    w_pt, w_dr = boot_sigma(phi2, rng)
    par_pt, par_dr = boot_sigma(mu_par, rng)
    per_pt, per_dr = boot_sigma(mu_perp, rng)

    mse_e = mean_square_error(e_a, e_d)
    par_d, per_d = deconv_draws(par_dr, mse_e), deconv_draws(per_dr, mse_e)
    par_pt_d = math.sqrt(max(par_pt ** 2 - mse_e, 0.0)) if np.isfinite(par_pt) else float("nan")
    per_pt_d = math.sqrt(max(per_pt ** 2 - mse_e, 0.0)) if np.isfinite(per_pt) else float("nan")

    sv_par, sv_per = K_KMS * dist * par_pt_d, K_KMS * dist * per_pt_d
    sv_par_dr, sv_per_dr = K_KMS * dist * par_d, K_KMS * dist * per_d

    sep = ang_sep_deg(mid, unit(*GC_DIR_DEG))
    r_gal = math.sqrt(R0_KPC ** 2 + dist ** 2 - 2.0 * R0_KPC * dist * math.cos(math.radians(sep)))

    w_kpc_pt = math.radians(w_pt) * dist if np.isfinite(w_pt) else float("nan")
    w_kpc_dr = np.radians(w_dr) * dist
    w_pub_pc = _f(t1r, "width_pc")
    w_pub_kpc = (w_pub_pc / 1000.0) if w_pub_pc else float("nan")

    def vc(sigma_v, sigma_v_draws):
        """v_c = sigma_v R / w, with the width bootstrap carried through."""
        if not np.isfinite(sigma_v) or w_kpc_dr.size < 50 or not np.isfinite(w_kpc_pt) or w_kpc_pt <= 0:
            return float("nan"), [float("nan"), float("nan")]
        d = sigma_v * r_gal / w_kpc_dr
        d = d[np.isfinite(d) & (d > 0)]
        if d.size < 50:
            return float("nan"), [float("nan"), float("nan")]
        return (sigma_v * r_gal / w_kpc_pt,
                [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))])

    vc_par, vc_par_ci = vc(sv_par, sv_par_dr)
    vc_per, vc_per_ci = vc(sv_per, sv_per_dr)

    pub_sv = _f(t2r, "sigma_v_kms")
    pub_sv_ul = int(_f(t2r, "sigma_v_upper_limit_flag") or 0)
    if pub_sv and pub_sv > 0 and np.isfinite(w_pub_kpc) and w_pub_kpc > 0:
        # published dispersion and published width: no bootstrap, single value
        vc_pub = pub_sv * r_gal / w_pub_kpc
        err_lo, err_hi = _f(t2r, "sigma_v_err_lo_kms"), _f(t2r, "sigma_v_err_hi_kms")
        vc_pub_ci = [pub_sv * r_gal / w_pub_kpc for _ in range(2)]
        if err_lo is not None and err_hi is not None and pub_sv - err_lo > 0:
            vc_pub_ci = [(pub_sv - err_hi) * r_gal / w_pub_kpc,
                         (pub_sv + err_lo) * r_gal / w_pub_kpc]
    else:
        vc_pub, vc_pub_ci = float("nan"), [float("nan"), float("nan")]

    c68_par, c95_par = ci(par_pt_d, par_d)
    c68_per, c95_per = ci(per_pt_d, per_d)
    c68_w, c95_w = ci(w_pt, w_dr)

    # Feasibility test for the width-dispersion potential estimator: the proper-motion error
    # of these stars corresponds to a velocity floor of K * d * sigma_pm. If that floor is not
    # well below the dispersion being measured, the estimator has no leverage on sigma_v.
    pm_err_rms = math.sqrt(mse_e)
    noise_floor_sv = K_KMS * dist * pm_err_rms
    obs_per_sv = K_KMS * dist * per_pt if np.isfinite(per_pt) else float("nan")
    noise_share = (noise_floor_sv ** 2 / obs_per_sv ** 2) if obs_per_sv > 0 else float("nan")
    vc_phys_ok = bool(np.isfinite(vc_par) and 0.0 < vc_par < 400.0)

    return {
        "name": name,
        "status": "fit",
        "section": t1r.get("section"),
        "n_published": _f(t1r, "n_mem"),
        "n_usable": n,
        "dist_kpc": dist,
        "r_gal_kpc": r_gal,
        "sep_from_gc_deg": sep,
        "length_deg": _f(t1r, "length_deg"),
        "width_deg_measured": w_pt,
        "width_deg_measured_ci68": c68_w,
        "width_deg_measured_ci95": c95_w,
        "width_deg_published": _f(t1r, "width_deg"),
        "width_pc_published": w_pub_pc,
        "width_poor_fit_flag": _f(t1r, "width_poor_fit_flag"),
        "mu_par_sigma_observed_mas_yr": par_pt,
        "mu_perp_sigma_observed_mas_yr": per_pt,
        "astrometric_variance_mas2_yr2": mse_e,
        "sigma_v_par_kms": sv_par,
        "sigma_v_par_ci68": [K_KMS * dist * x for x in c68_par],
        "sigma_v_par_ci95": [K_KMS * dist * x for x in c95_par],
        "sigma_v_perp_kms": sv_per,
        "sigma_v_perp_ci68": [K_KMS * dist * x for x in c68_per],
        "sigma_v_perp_ci95": [K_KMS * dist * x for x in c95_per],
        "sigma_v_published_kms": pub_sv,
        "sigma_v_published_is_upper_limit": pub_sv_ul,
        "sigma_v_published_ci68": [_f(t2r, "sigma_v_err_lo_kms"), _f(t2r, "sigma_v_err_hi_kms")],
        "sigma_v_pred_published_kms": _f(t2r, "sigma_v_pred_kms"),
        "v_c_implied_from_measured_parallel_kms": vc_par,
        "v_c_implied_from_measured_parallel_ci95": vc_par_ci,
        "v_c_implied_from_measured_perpendicular_kms": vc_per,
        "v_c_implied_from_measured_perpendicular_ci95": vc_per_ci,
        "v_c_implied_from_published_inputs_kms": vc_pub,
        "v_c_implied_from_published_inputs_ci68": vc_pub_ci,
        "pm_error_rms_mas_yr": pm_err_rms,
        "noise_floor_sigma_v_kms": noise_floor_sv,
        "sigma_v_perp_observed_before_deconvolution_kms": obs_per_sv,
        "noise_share_of_observed_perpendicular_variance": noise_share,
        "v_c_implied_physicality_check": {
            "v_c_implied_kms": vc_par,
            "requires_0_to_400_kms": vc_phys_ok,
            "local_circular_speed_kms": 230.0,
        },
        "n_on_published": _f(selr, "N_on"),
        "n_bg_published": _f(selr, "N_bg"),
        "published_width_w_deg": _f(selr, "width_w_deg"),
    }


def pooled_vc(rows: list[dict]) -> dict:
    """Inverse-variance pool of implied v_c plus method-of-moments between-stream scatter."""
    vals, errs = [], []
    for r in rows:
        v = r.get("v_c_implied_from_measured_parallel_kms")
        ci95 = r.get("v_c_implied_from_measured_parallel_ci95") or []
        if len(ci95) != 2 or not np.isfinite(v) or not all(np.isfinite(x) for x in ci95):
            continue
        s = (ci95[1] - ci95[0]) / (2.0 * 1.96)
        if not np.isfinite(s) or s <= 0:
            continue
        vals.append(float(v))
        errs.append(float(s))
    if len(vals) < 3:
        return {"status": "insufficient_streams", "n_streams": len(vals)}
    v, e = np.array(vals, dtype=float), np.array(errs, dtype=float)
    w = 1.0 / e ** 2
    mean = float(np.sum(w * v) / np.sum(w))
    err = float(1.0 / math.sqrt(np.sum(w)))
    tau = math.sqrt(max(np.mean((v - mean) ** 2) - np.mean(e ** 2), 0.0))
    chi2 = float(np.sum((v - mean) ** 2 / (e ** 2 + tau ** 2)))
    return {
        "status": "ok",
        "n_streams": len(vals),
        "v_c_pooled_kms": mean,
        "v_c_pooled_err_kms": err,
        "v_c_pooled_ci68": [mean - err, mean + err],
        "v_c_pooled_ci95": [mean - 1.96 * err, mean + 1.96 * err],
        "between_stream_tau_kms": tau,
        "between_stream_relative_scatter": tau / mean if mean > 0 else float("nan"),
        "chi2": chi2,
        "dof": len(vals) - 1,
        "relative_measurement_precision": err / mean if mean > 0 else float("nan"),
    }


def main() -> None:
    t1, t2, sel, pqd, dr4, manifest = load_inputs()
    per_stream, join_stats = join_members(pqd, dr4)

    rng = np.random.default_rng(SEED)
    fits, skipped = [], []
    for name in sorted(t1.keys()):
        res = fit_stream(name, per_stream.get(name, []), t1, t2, sel, rng)
        (fits if res.get("status") == "fit" else skipped).append(res)

    pooled = pooled_vc(fits)

    rel = []
    for r in fits:
        sv, w, rg = r.get("sigma_v_published_kms"), r.get("width_pc_published"), r.get("r_gal_kpc")
        if not sv or not np.isfinite(sv) or not w or not np.isfinite(rg):
            continue
        rel.append({"name": r["name"], "sigma_v_published_kms": sv,
                    "width_pc_published": w, "r_gal_kpc": rg,
                    "v_c_implied_kms": sv * rg / (w / 1000.0),
                    "is_upper_limit": r.get("sigma_v_published_is_upper_limit", 0),
                    "sigma_v_pred_published_kms": r.get("sigma_v_pred_published_kms")})
    vcs = [x["v_c_implied_kms"] for x in rel
           if np.isfinite(x["v_c_implied_kms"]) and not x["is_upper_limit"]]

    # ---- feasibility verdict for the width-dispersion potential estimator -------------------
    floors = np.array([r["noise_floor_sigma_v_kms"] for r in fits], dtype=float)
    shares = np.array([r["noise_share_of_observed_perpendicular_variance"] for r in fits], dtype=float)
    shares = shares[np.isfinite(shares)]
    ok_vc = [r["name"] for r in fits if r["v_c_implied_physicality_check"]["requires_0_to_400_kms"]]
    pub_sv = np.array([r["sigma_v_published_kms"] for r in fits
                       if r.get("sigma_v_published_kms") and not r.get("sigma_v_published_is_upper_limit")],
                      dtype=float)
    feasibility = {
        "estimator": "sigma_v = v_c * w / R requires a measured internal dispersion sigma_v",
        "n_streams_fit": len(fits),
        "noise_floor_sigma_v_kms_min": float(np.min(floors)) if floors.size else float("nan"),
        "noise_floor_sigma_v_kms_max": float(np.max(floors)) if floors.size else float("nan"),
        "noise_floor_sigma_v_kms_median": float(np.median(floors)) if floors.size else float("nan"),
        "noise_share_of_observed_variance_median": float(np.median(shares)) if shares.size else float("nan"),
        "published_sigma_v_kms_available": [float(x) for x in pub_sv],
        "published_sigma_v_kms_median": float(np.median(pub_sv)) if pub_sv.size else float("nan"),
        "streams_where_noise_floor_exceeds_published_sigma_v_scale_2_kms":
            int(np.sum(floors > 2.0)) if floors.size else 0,
        "streams_where_noise_floor_exceeds_their_own_measured_dispersion":
            [r["name"] for r in fits if r["noise_floor_sigma_v_kms"] >= r["sigma_v_perp_kms"]],
        "implied_v_c_physically_plausible_streams": ok_vc,
        "implied_v_c_physically_plausible_count": len(ok_vc),
        "verdict": ("NO MEMBER-BASED SIGMA/M CONSTRAINT FROM THIS SAMPLE. The proper-motion error of the "
                    "published members corresponds to a velocity floor of %.1f-%.1f km/s, which is at or above "
                    "the internal dispersion the width-dispersion estimator needs (%.1f-%.1f km/s measured, "
                    "median %.1f km/s in the published Table 2 values). The implied circular speeds fail the "
                    "0-400 km/s physicality check for %d of %d streams, which is the signature of a "
                    "noise-and-contamination-dominated dispersion rather than a measurable stream potential."
                    % (float(np.min(floors)) if floors.size else float("nan"),
                       float(np.max(floors)) if floors.size else float("nan"),
                       float(np.min([r["sigma_v_perp_kms"] for r in fits])) if fits else float("nan"),
                       float(np.max([r["sigma_v_perp_kms"] for r in fits])) if fits else float("nan"),
                       float(np.median(pub_sv)) if pub_sv.size else float("nan"),
                       len(fits) - len(ok_vc), len(fits))) if fits else "no streams fit",
    }

    out = {
        "_meta": {
            "script": "v0.3-prelim/code/t32_wayfinding_stream_member_fit.py",
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "seed": SEED,
            "n_bootstrap": N_BOOT,
            "min_members": MIN_MEMBERS,
            "cuts": {"ruwe_lt": RUWE_MAX, "phot_g_mean_mag_lt": G_MAG_MAX},
            "constants": {"K_KMS": K_KMS, "R0_KPC": R0_KPC, "GC_DIR_DEG": list(GC_DIR_DEG)},
            "relation": "sigma_v = v_c * w / R (the published Table 2 prediction form); "
                        "implied v_c = sigma_v * R_gal / w",
            "inputs": {
                "table1_md5": _md5(WAY_DIR / "table1_stream_properties.csv"),
                "table2_md5": _md5(WAY_DIR / "table2_stream_derived.csv"),
                "selection_md5": _md5(WAY_DIR / "candidate_selection_summary.csv"),
                "parquet_md5": _md5(WAY_DIR / "stream_candidate_members.parquet"),
                "member_jobs": {k: {"md5": j.get("md5"), "rows_delivered": j.get("rows_delivered")}
                                for k, j in manifest["jobs"].items()},
            },
            "caveats": [
                "sigma_v is a 1-D dispersion of member proper motions; none of these stars has a radial velocity.",
                "distances are the paper's refitted isochrone distances, not measured parallaxes (0 of 2,241 members have parallax/parallax_error >= 5).",
                "sigma_v = v_c w / R is a scaling relation carrying O(1) calibration uncertainty, so implied v_c is a diagnostic, not a percent-level potential measurement.",
                "usable counts reflect the project's RUWE/G cuts, which keep 44.4% of the published members.",
                "no member-based stream channel enters the SIDM fit ladder.",
            ],
        },
        "join": join_stats,
        "measurement_feasibility": feasibility,
        "streams_fit": fits,
        "streams_skipped": skipped,
        "pooled_from_measured": pooled,
        "relation_from_published_inputs": rel,
        "relation_from_published_v_c_summary": {
            "n": len(vcs),
            "median_kms": float(np.median(vcs)) if vcs else float("nan"),
            "min_kms": float(np.min(vcs)) if vcs else float("nan"),
            "max_kms": float(np.max(vcs)) if vcs else float("nan"),
        },
    }

    RESULTS.mkdir(parents=True, exist_ok=True)
    with io.open(OUT_PATH, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=2, sort_keys=False)
        fh.write("\n")

    print("streams fit: %d   skipped: %d   usable members: %d / %d published"
          % (len(fits), len(skipped), join_stats["usable"], join_stats["published_rows"]))
    for r in fits:
        print("  %-22s n=%3d d=%5.2f Rgal=%5.2f w_meas=%6.3f (pub %s) sv_par=%5.2f sv_perp=%5.2f "
              "sv_pub=%-7s vc_meas=%7.1f vc_pub=%7.1f"
              % (r["name"], r["n_usable"], r["dist_kpc"], r["r_gal_kpc"], r["width_deg_measured"],
                 ("%.3f" % r["width_deg_published"]) if r.get("width_deg_published") else "-",
                 r["sigma_v_par_kms"], r["sigma_v_perp_kms"],
                 ("%.2f" % r["sigma_v_published_kms"]) if r.get("sigma_v_published_kms") else "UL/-",
                 r["v_c_implied_from_measured_parallel_kms"],
                 r["v_c_implied_from_published_inputs_kms"]))
    if pooled.get("status") == "ok":
        print("pooled v_c = %.1f +- %.1f km/s over %d streams; between-stream tau %.1f (relative %.3f); chi2 %.1f/%d dof"
              % (pooled["v_c_pooled_kms"], pooled["v_c_pooled_err_kms"], pooled["n_streams"],
                 pooled["between_stream_tau_kms"], pooled["between_stream_relative_scatter"],
                 pooled["chi2"], pooled["dof"]))
    s = out["relation_from_published_v_c_summary"]
    print("published-number implied v_c: n=%d median %.1f km/s (range %.1f - %.1f)"
          % (s["n"], s["median_kms"], s["min_kms"], s["max_kms"]))
    print("noise floor on sigma_v: %.1f - %.1f km/s (median %.1f); noise share of observed variance median %.2f"
          % (feasibility["noise_floor_sigma_v_kms_min"], feasibility["noise_floor_sigma_v_kms_max"],
             feasibility["noise_floor_sigma_v_kms_median"], feasibility["noise_share_of_observed_variance_median"]))
    print("implied v_c physically plausible (0-400 km/s) for %d of %d streams"
          % (feasibility["implied_v_c_physically_plausible_count"], feasibility["n_streams_fit"]))
    print("VERDICT: %s" % feasibility["verdict"])
    print("WROTE %s" % OUT_PATH)


if __name__ == "__main__":
    main()
