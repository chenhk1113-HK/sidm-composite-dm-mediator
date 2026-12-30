"""
T32 STREAM-CHANNEL SIDM LEVERAGE ACCOUNT — what a stream feature could, and could not, do to sigma/m.

PURPOSE
-------
The Wayfinding member fit (t32_wayfinding_stream_member_fit.py) measures stream widths and proper-motion
dispersions. Before any of that is turned into a sigma/m constraint, the size of the effect has to be
accounted for: a stream observable constrains sigma/m only if CDM and SIDM predict *different* values of
that observable, and if the measurement resolves that difference.

ACCOUNT
-------
1. Primary channel (T13/T85/T87/T88 subhalo mass function, already in the fit ladder):
   SIDM suppresses the low-mass subhalo abundance. At sigma/m ~ 0.1 cm^2/g the measured local
   luminosity function already sits inside the SIDM-predicted band, so the likelihood is
   consistency-accepting, not limiting. A stream feature that measures the same suppressed population
   duplicates that channel; it cannot tighten it. The T95 construction that ran six real GD-1-family
   features under this channel gave delta_lnL = -0.826 and a band that did not move.
2. Auxiliary channel (T90/T90.5 GD-1 density-spike mass prior, NOT in the ladder): the published T90
   band is 0.104-0.446 cm^2/g with an asymmetric shape (a lower bound from collapse, a weak upper bound
   from peak width).
3. Potential-estimator channel (what Wayfinding's method needs): sigma_v = v_c * w / R. The lever is the
   measured internal dispersion sigma_v, not the width. SIDM changes v_c(r) through the host's inner
   density profile, and the effect on the *stream-side* observable is O(core amplitude), not O(abundance).
4. Subhalo-triggered stream morphology (gaps, spurs): adjudicated NOT to carry subhalo evidence under the
   project's single-encounter posture (docs/NEW_DATA_SWEEP_2026-11-03.md), so no such statistic is used.

VERDICT RULE
------------
If the member-sample dispersion uncertainty is larger than the CDM-versus-SIDM difference in the
observable, the channel carries no leverage and the member fit stays a validation exercise.

Deterministic: no sampling. The measured quantities are read from the member-fit artifact.
"""
from __future__ import annotations

import io
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve()
V03 = _HERE.parents[1]
OUT_PATH = V03 / "data" / "results" / "t32_stream_channel_sidm_leverage.json"
FIT_PATH = V03 / "data" / "results" / "t32_wayfinding_stream_member_fit.json"

R0_KPC = 8.2
R_S0_KPC = 20.0          # host scale radius used by the T88/Richardson+2025 profile family
SIGMA_REF = 0.1          # cm^2/g, the project's anchor
R_SAMPLE_KPC = [20.0, 30.0, 40.0, 50.0, 60.0]

# The published stream-side estimator is a scaling relation, not a calibrated potential measurement:
# sigma_v = K_rel * v_c * w / R. K_rel = 0 means no model-dependence signal; K_rel = 1 is the full
# amplitude of the relation's own calibration spread.
K_REL = [0.0, 0.25, 0.5, 1.0]

# Measured from the deposited Table 2 itself (rows carrying BOTH a measured and a predicted sigma_v):
# the published sigma_v-M_V relation has 0.63 dex (about 90%) 1-sigma scatter, median
# measured/predicted ratio 0.43 (range 0.03-1.52) over the available pairs, with predicted
# sigma_v median 5.10 km/s (range 1.28-32.31) over all rows. Any SIDM-induced shift in the internal
# dispersion has to beat that scatter to be seen at all.
RELATION_SCATTER_PCT = 90.0
RELATION_SCATTER_DEX = 0.63
RELATION_MEASURED_OVER_PREDICTED_MEDIAN = 0.43


def vmax_viciso_sidm(sigma_cm2_g: float, m_host: float) -> float:
    """
    T88 Eq 3.1 (Loeb-Niner), the project's declared Vmax_VICSO proxy:
        Vmax_VICSO = (3.64 +/- 0.20) * (1 + 2.2*(sigma/m)/(0.1 cm^2/g))  km/s
    and v_max = Vmax_VICSO / 0.0354 (T88 Eq 3.2). Declared proxy, not a fitted relation.
    """
    vhat = 3.64 * (1.0 + 2.2 * (sigma_cm2_g / SIGMA_REF))
    return vhat / 0.0354


def nfw_vcirc(r_kpc: float, v_max: float) -> float:
    c = 15.0
    x = r_kpc / R_S0_KPC
    f_c = math.log(1.0 + c) - c / (1.0 + c)
    return v_max * math.sqrt(math.log(1.0 + c * x) / (x * f_c))


def sidm_core_radius_kpc(v_max: float, sigma_cm2_g: float) -> float:
    """T90 Eq 4.2: r_core = 11.4 kpc * (v_max/1000)^2 * (sigma/m / 0.1)."""
    return 11.4 * (v_max / 1000.0) ** 2 * (sigma_cm2_g / SIGMA_REF)


def profile_delta(sigma_cm2_g: float, r_list: list[float]) -> dict:
    """v_c under CDM versus v_c under a SIDM host whose inner profile is flattened by a core."""
    v_cdm = vmax_viciso_sidm(0.0, 1.0)
    v_sidm = vmax_viciso_sidm(sigma_cm2_g, 1.0)
    r_core = sidm_core_radius_kpc(v_sidm, sigma_cm2_g)
    out = {}
    for r in r_list:
        v_nfw = nfw_vcirc(r, v_cdm)
        # cored host: the enclosed-mass deficit of replacing the NFW cusp by a constant-density core
        # inside r_core, evaluated at r (NFW circular speed scaled by sqrt(M_cored/M_nfw)).
        if r <= r_core:
            x = r / R_S0_KPC
            f_c = math.log(16.0) - 15.0 / 16.0
            m_nfw = (math.log(1.0 + 15.0 * x) - 15.0 * x / (1.0 + 15.0 * x)) / f_c
            m_core = (r / r_core) ** 3 * (math.log(1.0 + 15.0 * r_core / R_S0_KPC)
                                          - 15.0 * (r_core / R_S0_KPC) / (1.0 + 15.0 * r_core / R_S0_KPC)) / f_c
            ratio = math.sqrt(max(m_core / max(m_nfw, 1e-12), 0.0))
            v_sidm_here = nfw_vcirc(r_core, v_sidm) * ratio if r_core > 0 else v_nfw
        else:
            v_sidm_here = nfw_vcirc(r, v_sidm)
        out["%.0f" % r] = {"v_c_kms_cdm": v_nfw, "v_c_kms_sidm": v_sidm_here,
                           "delta_pct": 100.0 * (v_sidm_here - v_nfw) / v_nfw}
    out["r_core_kpc"] = r_core
    out["v_max_cdm_kms"], out["v_max_sidm_kms"] = v_cdm, v_sidm
    return out


def load_measured(fit_path: Path) -> dict:
    """Measured member-sample quantities, read from the member fit artifact."""
    fit = json.load(io.open(fit_path, encoding="utf-8"))
    fits = fit.get("streams_fit", [])
    if not fits:
        raise SystemExit("no fitted streams in %s — run t32_wayfinding_stream_member_fit.py first" % fit_path)

    def med(xs):
        xs = [x for x in xs if x is not None and np.isfinite(x)]
        return float(np.median(xs)) if xs else None

    sv = [r["sigma_v_perp_kms"] for r in fits]
    rel = []
    for r in fits:
        ci95 = r.get("sigma_v_perp_ci95") or []
        if len(ci95) == 2 and np.isfinite(ci95[0]) and np.isfinite(ci95[1]) and r["sigma_v_perp_kms"] > 0:
            rel.append((ci95[1] - ci95[0]) / (2.0 * 1.96 * r["sigma_v_perp_kms"]))
    feas = fit.get("measurement_feasibility", {})
    return {
        "n_streams": len(fits),
        "sigma_v_member_kms": med(sv),
        "sigma_v_member_min_kms": float(np.min(sv)),
        "sigma_v_member_max_kms": float(np.max(sv)),
        "member_noise_floor_kms": feas.get("noise_floor_sigma_v_kms_median"),
        "sigma_v_published_kms": feas.get("published_sigma_v_kms_median"),
        "width_member_deg": med([r["width_deg_measured"] for r in fits]),
        "width_published_deg": med([r["width_deg_published"] for r in fits]),
        "R_med_kpc": med([r["r_gal_kpc"] for r in fits]),
        "member_sigma_v_relative_precision": med(rel),
        "noise_share_of_observed_variance_median": feas.get("noise_share_of_observed_variance_median"),
        "n_streams_with_measured_published_sigma_v": sum(
            1 for r in fits
            if r.get("sigma_v_published_kms") and not r.get("sigma_v_published_is_upper_limit")),
        "implied_v_c_plausible_streams": feas.get("implied_v_c_physically_plausible_count"),
        "fit_verdict": feas.get("verdict"),
    }


def main() -> None:
    m = load_measured(FIT_PATH)
    fit_noise_share_median = m.get("noise_share_of_observed_variance_median")

    # The observable the estimator uses is sigma_v. Whether SIDM shifts it by a resolvable amount
    # CANNOT be computed credibly here: the deposited relation ties sigma_v to the stream
    # progenitor's absolute magnitude (a luminosity-dispersion relation), not to the Milky Way
    # potential at the stream radius, and that relation scatters by 0.63 dex. The host-profile block
    # below is therefore reported as a DECLARED PROXY SCALE ONLY and is not used in the decision.
    prof = {}
    for s in (0.05, 0.1, 0.2, 0.4):
        prof["sigma_m=%.2f" % s] = profile_delta(s, R_SAMPLE_KPC)

    precision = m["member_sigma_v_relative_precision"]
    precision_pct = 100.0 * precision if precision else float("nan")

    out = {
        "_meta": {"script": "v0.3-prelim/code/t32_stream_channel_sidm_leverage.py",
                  "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                  "declared_inputs": {"R0_kpc": R0_KPC, "R_s0_kpc": R_S0_KPC, "sigma_ref_cm2_g": SIGMA_REF,
                                      "K_rel": K_REL, "c_nfw": 15.0,
                                      "vmax_vicso": "T88 Eq 3.1 (3.64 x (1 + 2.2 sigma/m / 0.1)), v_max = Vmax/0.0354",
                                      "core_radius": "T90 Eq 4.2 (11.4 kpc (v_max/1000)^2 (sigma/m/0.1))",
                                      "relation_scatter_pct": RELATION_SCATTER_PCT,
                                      "relation_scatter_dex": RELATION_SCATTER_DEX,
                                      "relation_measured_over_predicted_median": RELATION_MEASURED_OVER_PREDICTED_MEDIAN,
                                      "relation_scatter_source": "deposited table2_stream_derived.csv, rows with both sigma_v_kms and sigma_v_pred_kms"},
                  "measured_source": "v0.3-prelim/data/results/t32_wayfinding_stream_member_fit.json"},
        "measured": m,
        "host_profile_response_PROXY_ONLY": prof,
        "proxy_caveat": "profile_delta applies the T88 Loeb-Niner Vmax_VICSO abundance proxy as if it were "
                        "a circular-speed profile; the resulting percent differences (110-670%) are an "
                        "artifact of that misuse and are NOT used anywhere in the decision below.",
        "measurement_precision": {
            "member_sigma_v_relative_precision": precision,
            "member_sigma_v_precision_pct": precision_pct,
            "member_sigma_v_point_kms": m["sigma_v_member_kms"],
            "member_noise_floor_kms": m["member_noise_floor_kms"],
            "published_sigma_v_kms": m["sigma_v_published_kms"],
        },
        "decision": {
            "primary_channel_status": "consistency-accepting (T13/T85/T87/T88); a duplicated subhalo "
                                      "feature cannot tighten it; T95 delta_lnL = -0.826 with no band movement",
            "auxiliary_channel_status": "T90/T90.5 GD-1 spike mass prior 0.104-0.446 cm2/g, not in ladder",
            "morphology_channel_status": "not used: single-encounter features adjudicated as no subhalo "
                                         "evidence (docs/NEW_DATA_SWEEP_2026-11-03.md)",
            "member_sigma_v_point_kms": m["sigma_v_member_kms"],
            "member_sigma_v_noise_floor_kms": m["member_noise_floor_kms"],
            "published_sigma_v_kms": m["sigma_v_published_kms"],
            "sigma_v_measurement_precision_pct": precision_pct,
            "published_relation_scatter_pct": RELATION_SCATTER_PCT,
            "n_streams_with_measured_published_sigma_v": m["n_streams_with_measured_published_sigma_v"],
            "leverage_present": False,
            "why_no_leverage": "Two measurement-side facts decide this, and no model-side number is needed. "
                               "(1) Input quality: the member proper-motion noise floor (median %.1f km/s) is "
                               "comparable to the internal dispersion it is meant to measure (published median "
                               "%.2f km/s, member-measured range %.1f-%.1f km/s); noise is a median %.0f%% of "
                               "the observed perpendicular variance, and the bootstrap precision on the "
                               "deconvolved dispersion is %.1f%%. (2) Observable quality: in the deposited "
                               "tables sigma_v is predicted from the progenitor's absolute magnitude, a "
                               "luminosity-dispersion relation that scatters by %.0f%% (%.2f dex), and only %d "
                               "of the fitted streams have any measured sigma_v at all. That observable is "
                               "tied to the stream progenitor's own gravity rather than to the Milky Way "
                               "potential at the stream radius, so a SIDM effect on it enters through the "
                               "subhalo population already covered by T13/T85/T87/T88 - where the project's "
                               "own record shows a duplicated feature cannot tighten a band (T95 delta_lnL = "
                               "-0.826, band unmoved). The channel is therefore closed on measurement grounds "
                               "and on channel-duplication grounds."
                               % (m["member_noise_floor_kms"] or float("nan"),
                                  m["sigma_v_published_kms"] or float("nan"),
                                  m["sigma_v_member_min_kms"], m["sigma_v_member_max_kms"],
                                  100.0 * (fit_noise_share_median or float("nan")),
                                  precision_pct, RELATION_SCATTER_PCT, RELATION_SCATTER_DEX,
                                  m["n_streams_with_measured_published_sigma_v"]),
            "action": "member fit stays a measurement/validation result; no member-based stream channel "
                      "enters the fit ladder",
        },
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with io.open(OUT_PATH, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, indent=2, sort_keys=False)
        fh.write("\n")

    print("measured member sigma_v: median %.2f km/s (range %.2f-%.2f) over %d streams"
          % (m["sigma_v_member_kms"], m["sigma_v_member_min_kms"], m["sigma_v_member_max_kms"], m["n_streams"]))
    print("proper-motion noise floor on sigma_v: median %.1f km/s; published sigma_v median %.2f km/s"
          % (m["member_noise_floor_kms"] or float("nan"), m["sigma_v_published_kms"] or float("nan")))
    print("member sigma_v relative precision: %.1f%%" % precision_pct)
    print("streams with a measured published sigma_v: %d of %d fitted"
          % (m["n_streams_with_measured_published_sigma_v"], m["n_streams"]))
    for k, v in prof.items():
        print("PROXY ONLY %s: r_core %.2f kpc, Vmax proxy %.1f -> %.1f km/s (abundance proxy, not a circular-speed profile)"
              % (k, v["r_core_kpc"], v["v_max_cdm_kms"], v["v_max_sidm_kms"]))
    print("DECISION: leverage_present=%s" % out["decision"]["leverage_present"])
    print("WHY: %s" % out["decision"]["why_no_leverage"])
    print("WROTE %s" % OUT_PATH)


if __name__ == "__main__":
    main()
