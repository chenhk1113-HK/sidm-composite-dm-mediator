"""TRIAL sampled experiment: dynesty nested sampling on the real T207 8-channel likelihood.

Purpose
-------
The SOP.md trial's first pass (t207_sparc_verification) is DETERMINISTIC, so it never
exercised the seed-and-interval path that the repro-check unit exists to protect. This
script is the sampled counterpart: a real dynesty run on the real T207 joint likelihood,
writing the seed and an earned credible interval through the repository's own
repro_contract, so the SOP.md Phase 2/3 seed discipline is tested end to end.

It is a TRIAL artifact, not a headline result:
  * nlive is deliberately small so the run completes in minutes, not the 60-70 min of the
    standing T207c emcee production run;
  * the output goes to outputs/trial_dynesty_t207.json, NOT to v0.3-prelim/data/results/,
    so no cited production artifact is overwritten;
  * the numbers are a seed-path and interval-path demonstration. They are NOT a quotable
    posterior - the standing nlive=500 MAP evidence is on a different scale.

Seed discipline (rule 32)
-------------------------
`rstate=np.random.default_rng(SEED)` is what makes dynesty reproducible; the global numpy
seed is deliberately SCRAMBLED before each run so a run that forgot to pin rstate would be
visibly non-repeatable. Same seed -> identical evidence; different seed -> different draw.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "v0.3-prelim" / "code"))

import numpy as np  # noqa: E402
import dynesty  # noqa: E402

from T207_three_term_fit import (  # noqa: E402
    log_likelihood_for_params, BOUNDS, PARAM_NAMES,
)
from repro_contract import (  # noqa: E402
    attach_reproducibility, posterior_summary,
)

OUT_PATH = REPO / "outputs" / "trial_dynesty_t207.json"
N_DIM = len(PARAM_NAMES)
LO = np.array([b[0] for b in BOUNDS], dtype=float)
HI = np.array([b[1] for b in BOUNDS], dtype=float)

#: Minimum effective sample size before a credible interval may be published.
#: ESS = 1 / sum(w^2); a run whose weight collapses onto a few points has ESS ~ 1 and its
#: weighted percentile is a point dressed as an interval.
MIN_ESS = 30.0


def loglike(theta):
    ll = log_likelihood_for_params(theta)
    if not np.isfinite(ll):
        return -1e300
    return float(ll)


def prior_transform(u):
    """Unit cube -> the BOUNDS box. Uniform in each parameter."""
    return LO + np.asarray(u) * (HI - LO)


def run_once(seed: int, nlive: int, dlogz: float, scramble_global: int, maxcall: int):
    """One dynesty run with rstate pinned to `seed` and the GLOBAL numpy seed scrambled.

    Scrambling the global seed proves the run depends on rstate, not on ambient global state.
    """
    np.random.seed(scramble_global)
    t0 = time.time()
    sampler = dynesty.NestedSampler(
        loglike, prior_transform, N_DIM,
        nlive=nlive, rstate=np.random.default_rng(seed),
    )
    sampler.run_nested(dlogz=dlogz, print_progress=False, maxcall=maxcall)
    return sampler.results, time.time() - t0


def summarise(results, seed: int, nlive: int, dlogz: float, elapsed: float,
              maxcall: int) -> dict:
    weights = np.asarray(results.importance_weights(), dtype=float)
    samples = results.samples
    ncall = int(np.sum(results.ncall))

    # ---- convergence gate: a budget-truncated run must NOT publish an interval ----
    # `run_nested(maxcall=...)` returns silently when the call budget is exhausted; the
    # result then has NOT converged and its importance weights collapse onto a handful of
    # points, so a weighted percentile is a point dressed as an interval.
    truncated = ncall >= maxcall
    ess = float(1.0 / np.sum(weights ** 2))
    converged = (not truncated) and ess >= MIN_ESS

    # repro_contract.posterior_summary checks the label/chain-width match itself.
    post = posterior_summary(samples, PARAM_NAMES, weights=weights)

    if not converged:
        # Keep the raw samples for inspection but label the interval as not earned.
        for p in PARAM_NAMES:
            post[p]["credible_16_84"] = None
            post[p]["interval_status"] = "NOT_EARNED"
        post["_meta"]["interval_status"] = "NOT_EARNED"
        post["_meta"]["reason"] = (
            f"budget_truncated={truncated} (ncall={ncall} >= maxcall={maxcall}), "
            f"effective_sample_size={ess:.3f} < MIN_ESS={MIN_ESS}"
        )

    payload = {
        "metadata": {
            "description": "SOP.md TRIAL sampled run - dynesty on the real T207 8-channel "
                           "joint likelihood. Trial artifact, NOT a quotable posterior.",
            "likelihood": "T207_three_term_fit.log_likelihood_for_params",
            "n_dim": N_DIM,
            "nlive": nlive,
            "dlogz": dlogz,
            "maxcall": maxcall,
            "elapsed_s": elapsed,
            "sampler": "dynesty.NestedSampler",
            "rstate": "numpy.random.default_rng(seed)",
        },
        "convergence": {
            "converged": converged,
            "budget_truncated": truncated,
            "ncall": ncall,
            "maxcall": maxcall,
            "effective_sample_size": ess,
            "min_ess_required": MIN_ESS,
            "weights_max": float(weights.max()),
            "n_weights_above_1e6": int((weights > 1e-6).sum()),
        },
        "log_Z": float(results.logz[-1]),
        "log_Z_err": float(results.logzerr[-1]),
        "n_samples": int(samples.shape[0]),
        "ncall": ncall,
        "posterior": post,
        "per_channel_log_L_at_median": log_likelihood_for_params(
            np.array([post[p]["median"] for p in PARAM_NAMES]), return_per_channel=True,
        ),
        "scope_limits": [
            "nlive is deliberately small (trial speed), so log Z is on a DIFFERENT evidence "
            "scale from the standing nlive=500 MAP run (log Z -165.32 +/- 0.081).",
            "Output is written to outputs/, not v0.3-prelim/data/results/ - no cited "
            "production artifact is touched.",
            "This run exists to exercise the seed + credible-interval path, not to update "
            "any headline number.",
        ],
    }
    if not converged:
        payload["scope_limits"].insert(
            0,
            "NOT CONVERGED: the run exhausted its maxcall budget, so the posterior "
            "medians and log Z are NOT usable. Credible intervals are withheld "
            "(None / NOT_EARNED) rather than published as points.",
        )
    attach_reproducibility(
        payload, seed, sampler="dynesty.NestedSampler",
        n_samples=int(samples.shape[0]),
        sampler_options={"nlive": nlive, "dlogz": dlogz, "n_dim": N_DIM,
                         "maxcall": maxcall},
        note="Trial sampled run. Credible intervals are weighted 16/50/84 percentiles of the "
             "dynesty importance-weighted samples, produced by repro_contract.posterior_summary "
             "- but only when the run actually converged (see the convergence block).",
    )
    return payload


def main():
    SEED = 20261208
    NLIVE = 150
    DLOGZ = 1.0
    MAXCALL = 120000

    print(f"T207 dynesty trial run: n_dim={N_DIM}, nlive={NLIVE}, dlogz={DLOGZ}, seed={SEED}")
    print(f"  bounds box: {dict(zip(PARAM_NAMES, [f'{lo:g}..{hi:g}' for lo, hi in BOUNDS]))}")
    print()

    # --- run 1: pinned seed, scrambled global -------------------------------------------
    print("Run 1 (pinned rstate, global numpy seed scrambled to 999)...")
    r1, t1 = run_once(SEED, NLIVE, DLOGZ, 999, MAXCALL)
    print(f"  log Z = {r1.logz[-1]:.6f} +/- {r1.logzerr[-1]:.4f}   elapsed {t1:.1f} s")

    # --- run 2: same seed, DIFFERENT scrambled global -----------------------------------
    print("Run 2 (SAME pinned rstate, global numpy seed scrambled to 12345)...")
    r2, t2 = run_once(SEED, NLIVE, DLOGZ, 12345, MAXCALL)
    print(f"  log Z = {r2.logz[-1]:.6f} +/- {r2.logzerr[-1]:.4f}   elapsed {t2:.1f} s")

    # --- run 3: DIFFERENT seed ----------------------------------------------------------
    SEED_B = 20261209
    print(f"Run 3 (DIFFERENT pinned rstate seed={SEED_B})...")
    r3, t3 = run_once(SEED_B, NLIVE, DLOGZ, 999, MAXCALL)
    print(f"  log Z = {r3.logz[-1]:.6f} +/- {r3.logzerr[-1]:.4f}   elapsed {t3:.1f} s")
    print()

    # --- seed-discipline assertions -----------------------------------------------------
    same_seed_identical = float(r1.logz[-1]) == float(r2.logz[-1])
    same_seed_samples_identical = bool(np.allclose(r1.samples, r2.samples))
    diff_seed_differs = not np.isclose(float(r1.logz[-1]), float(r3.logz[-1]), atol=1e-9)

    print("SEED DISCIPLINE CHECKS (rule 32):")
    print(f"  same seed reproduces evidence exactly  : {same_seed_identical}  "
          f"({r1.logz[-1]:.12f} vs {r2.logz[-1]:.12f})")
    print(f"  same seed reproduces samples exactly   : {same_seed_samples_identical}")
    print(f"  different seed changes the draw        : {diff_seed_differs}  "
          f"({r1.logz[-1]:.6f} vs {r3.logz[-1]:.6f})")
    print()

    if not (same_seed_identical and same_seed_samples_identical):
        raise SystemExit("SEED CONTRACT FAILED: the same pinned seed did not reproduce the run. "
                         "rstate pinning is broken - the recorded seed would be decoration.")
    if not diff_seed_differs:
        raise SystemExit("SEED CONTRACT FAILED: a different seed produced the same draw. "
                         "The recorded seed carries no information.")
    print("SEED CONTRACT: PASS - the recorded seed is load-bearing.")
    print()

    payload = summarise(r1, SEED, NLIVE, DLOGZ, t1, MAXCALL)
    payload["seed_contract"] = {
        "same_seed_reproduces_evidence": same_seed_identical,
        "same_seed_reproduces_samples": same_seed_samples_identical,
        "different_seed_changes_draw": diff_seed_differs,
        "log_Z_run1": float(r1.logz[-1]),
        "log_Z_run2_same_seed": float(r2.logz[-1]),
        "log_Z_run3_diff_seed": float(r3.logz[-1]),
        "seed_run1_run2": SEED,
        "seed_run3": SEED_B,
        "global_numpy_seed_scrambled_per_run": [999, 12345, 999],
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved: {OUT_PATH}")
    print()

    conv = payload["convergence"]
    print("CONVERGENCE GATE:")
    print(f"  converged            : {conv['converged']}")
    print(f"  budget_truncated     : {conv['budget_truncated']} "
          f"(ncall={conv['ncall']} vs maxcall={conv['maxcall']})")
    print(f"  effective sample size: {conv['effective_sample_size']:.3f} "
          f"(min required {conv['min_ess_required']:g})")
    print(f"  max weight           : {conv['weights_max']:.6f} "
          f"({conv['n_weights_above_1e6']} samples above 1e-6)")
    print()

    if not conv["converged"]:
        print("*** INTERVALS WITHHELD - run did not converge. ***")
        print(f"    reason: {payload['posterior']['_meta']['reason']}")
        print("    The medians below are NOT a posterior and must not be quoted.")
        print()
        print(f"{'parameter':18s} {'median':>10s} {'credible_16_84':>26s}")
        for p in PARAM_NAMES:
            print(f"  {p:16s} {payload['posterior'][p]['median']:>10.4f} "
                  f"{'NOT_EARNED':>26s}")
    else:
        print(f"{'parameter':18s} {'median':>10s} {'credible_16_84':>26s}")
        for p in PARAM_NAMES:
            lo, hi = payload["posterior"][p]["credible_16_84"]
            print(f"  {p:16s} {payload['posterior'][p]['median']:>10.4f} "
                  f"[{lo:>10.4f}, {hi:>10.4f}]")
    print()
    print(f"log Z = {payload['log_Z']:.4f} +/- {payload['log_Z_err']:.4f}   "
          f"n_samples = {payload['n_samples']}   ncall = {payload['ncall']}")
    if not conv["converged"]:
        raise SystemExit(
            "CONVERGENCE GATE FAILED: the sampled run exhausted its maxcall budget and "
            "its effective sample size is below the minimum, so no credible interval was "
            "earned. The artifact is written with intervals withheld; re-run with a larger "
            "maxcall / nlive budget to obtain a usable posterior."
        )


if __name__ == "__main__":
    main()
