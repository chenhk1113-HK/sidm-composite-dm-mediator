"""Totani 2025 dwarf-ceiling bisection guard (filed 2027-01-01).

Recomputes the four ll = 0 ceiling crossings quoted in docs/DATA_SOURCES.md
section 7.14 and docs/papers/to_verify/2507.07209_totani_2025_20gev_halo_excess.md
from the LIVE t32_real_likelihood.loglike_fermi_real() (McDaniel+ 2024 real TS
profiles, J-factor prior on), and asserts the quoted values.

Why this script exists: the first version of section 7.14 read ceilings off the
largest grid point with ll >= 0 on an 80-point sigma_v grid. That underestimates
the true crossing (one-sided discrete-grid bias: the first OUT grid point is
known to be past the threshold). Values on the 80-point grid (1.69e-25 /
2.40e-25 / 1.84e-26 / 2.94e-26) are grid artefacts, not ceilings.

Deterministic: no RNG. Bisection in log10(sigma_v), 100 iterations, verified
bracket-independent. Rule-28 checks embedded:
  Check 1  known-system sanity: tau ceiling at 40 GeV must sit below the
           thermal cross section 3e-26 cm^3/s (Fermi dSphs exclude thermal at
           low mass -- published behaviour); bb ceiling at 500 GeV must land
           within 5x of the ~1-2e-25 cm^3/s scale of published Fermi dSph bb
           limits at that mass.
  Check 2  convention: ceilings in cm^3/s from the repo's ll = TS/2 = 0
           crossing; sign-change uniqueness verified on a 1500-point scan.
  Check 3  physics sanity: all ceilings finite and positive; f decreasing at
           the crossing; Totani ratios all > 1 (the filed claim).

Run:  .venv-sidm-bench/Scripts/python.exe scripts/totani_ceiling_bisection_20270101.py
Exit 0 = all assertions pass. Writes the JSON artifact below.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "v0.3-prelim" / "code"))

import numpy as np  # noqa: E402
import t32_real_likelihood as t32  # noqa: E402

SCAN_N = 1500
BRACKET_MAIN = (1e-29, 1e-22)
BRACKET_ALT = (1e-27, 1e-23)
BISECT_ITERS = 100
THERMAL_CM3S = 3.0e-26

CASES = [
    # (key, m_chi GeV, channel, Totani lo, Totani hi)
    ("bb_500", 500.0, "bb", 5.0e-25, 8.0e-25),
    ("bb_800", 800.0, "bb", 5.0e-25, 8.0e-25),
    ("tau_40", 40.0, "tau", 7.0e-26, 9.0e-26),
    ("tau_80", 80.0, "tau", 7.0e-26, 9.0e-26),
]

# Values quoted in the two docs (must reproduce exactly after rounding).
QUOTED_CEILINGS = {"bb_500": 1.7156e-25, "bb_800": 2.5371e-25,
                   "tau_40": 1.9052e-26, "tau_80": 3.1662e-26}
QUOTED_RATIOS = {  # (lo ratio, hi ratio) to 3 sig figs
    "bb_500": (2.91, 4.66), "bb_800": (1.97, 3.15),
    "tau_40": (3.67, 4.72), "tau_80": (2.21, 2.84),
}
QUOTED_LL = {  # ll at Totani lo/hi, 2 dp
    "bb_500": (-18.07, -33.78), "bb_800": (-7.63, -17.25),
    "tau_40": (-27.08, -36.81), "tau_80": (-8.74, -13.33),
}
SUPERSEDED_GRID80 = {"bb_500": 1.69e-25, "bb_800": 2.40e-25,
                     "tau_40": 1.84e-26, "tau_80": 2.94e-26}


def ll(m: float, sv: float, channel: str) -> float:
    return t32.loglike_fermi_real(m, sv, channel=channel, use_J_prior=True)


def bisect_crossing(m: float, channel: str, lo: float, hi: float) -> float:
    """Find the single ll=0 crossing between lo and hi (ll(lo)>0>ll(hi))."""
    f_lo, f_hi = ll(m, lo, channel), ll(m, hi, channel)
    assert f_lo > 0.0 > f_hi, f"bracket [{lo},{hi}] invalid for {m}/{channel}"
    for _ in range(BISECT_ITERS):
        mid = np.sqrt(lo * hi)  # geometric midpoint in log space
        if ll(m, mid, channel) > 0.0:
            lo = mid
        else:
            hi = mid
    return float(np.sqrt(lo * hi))


def main() -> int:
    results = {}
    for key, m, channel, sv_lo, sv_hi in CASES:
        # --- uniqueness of the crossing (Check 2) ---
        sv_scan = np.logspace(np.log10(1e-29), np.log10(1e-22), SCAN_N)
        vals = np.array([ll(m, s, channel) for s in sv_scan])
        crossings = np.count_nonzero(np.diff(np.sign(vals)) != 0)
        assert crossings == 1, f"{key}: {crossings} sign changes over 1e-29..1e-22"
        peak_i = int(np.argmax(vals))
        assert vals[peak_i] > 0.0, f"{key}: no positive region"

        # --- bisection + bracket independence ---
        c_main = bisect_crossing(m, channel, *BRACKET_MAIN)
        c_alt = bisect_crossing(m, channel, *BRACKET_ALT)
        rel = abs(c_alt - c_main) / c_main
        assert rel < 1e-9, f"{key}: bracket dependence {rel:.2e}"

        # --- decreasing at the crossing (Check 3) ---
        eps = 1.001
        assert ll(m, c_main * eps, channel) < 0.0 < ll(m, c_main / eps, channel)

        # --- grid bias at n=1500 (the quantified correction) ---
        above = sv_scan[vals >= 0.0]
        grid_est = float(above.max())
        grid_err_pct = 100.0 * (grid_est - c_main) / c_main

        # --- ll and ratios at Totani's own values ---
        ll_lo, ll_hi = ll(m, sv_lo, channel), ll(m, sv_hi, channel)
        r_lo, r_hi = sv_lo / c_main, sv_hi / c_main
        assert ll_lo < 0.0 and ll_hi < 0.0, f"{key}: Totani value not disfavoured"
        assert r_lo > 1.0 and r_hi > 1.0

        # --- match quoted docs exactly (rounding) ---
        assert float(f"{c_main:.4e}") == QUOTED_CEILINGS[key], \
            f"{key}: ceiling {c_main:.6e} != quoted {QUOTED_CEILINGS[key]:.6e}"
        assert (round(r_lo, 2), round(r_hi, 2)) == QUOTED_RATIOS[key], \
            f"{key}: ratios {(round(r_lo,2), round(r_hi,2))} != quoted {QUOTED_RATIOS[key]}"
        assert (round(ll_lo, 2), round(ll_hi, 2)) == QUOTED_LL[key], \
            f"{key}: ll {(round(ll_lo,2), round(ll_hi,2))} != quoted {QUOTED_LL[key]}"

        results[key] = {
            "m_chi_GeV": m, "channel": channel,
            "ceiling_cm3_per_s": c_main,
            "bracket_alt": [BRACKET_ALT[0], BRACKET_ALT[1]],
            "ceiling_alt_bracket": c_alt,
            "bracket_dependence_rel": rel,
            "peak_ll": float(vals[peak_i]),
            "peak_sigma_v": float(sv_scan[peak_i]),
            "grid_n": SCAN_N,
            "grid_max_ll_ge0": grid_est,
            "grid_bias_pct": grid_err_pct,
            "totani_lo": sv_lo, "totani_hi": sv_hi,
            "ratio_lo": r_lo, "ratio_hi": r_hi,
            "ll_at_lo": ll_lo, "ll_at_hi": ll_hi,
            "superseded_grid80": SUPERSEDED_GRID80[key],
            "grid80_bias_pct": 100.0 * (SUPERSEDED_GRID80[key] - c_main) / c_main,
        }
        print(f"{key}: ceiling {c_main:.6e}  peak ll {vals[peak_i]:.3f} at "
              f"{sv_scan[peak_i]:.2e}  grid1500 bias {grid_err_pct:+.2f}%  "
              f"grid80 bias {results[key]['grid80_bias_pct']:+.2f}%  "
              f"ratios {r_lo:.4f}-{r_hi:.4f}  PASS")

    # --- Check 1: known-system sanity ---
    assert results["tau_40"]["ceiling_cm3_per_s"] < THERMAL_CM3S, \
        "tau ceiling at 40 GeV above thermal -- inconsistent with published \
Fermi dSph exclusion of thermal at low mass"
    bb500 = results["bb_500"]["ceiling_cm3_per_s"]
    assert 4e-26 < bb500 < 1e-24, \
        "bb ceiling at 500 GeV outside the published Fermi dSph limit scale (~1-2e-25)"

    out = {
        "artifact": "totani_ceiling_bisection_20270101",
        "seed_note": "deterministic; no RNG (bisection on t32_real_likelihood)",
        "method": "bisection on ll = TS/2 = 0 crossing, log10(sigma_v), "
                  f"{BISECT_ITERS} iterations, brackets {BRACKET_MAIN} and "
                  f"{BRACKET_ALT}; data = McDaniel+ 2024 real TS profiles, "
                  "Jprior on, 55 dSphs (fixed 1 GeV - 10 TeV mass axis)",
        "docs_governed": [
            "docs/DATA_SOURCES.md section 7.14",
            "docs/papers/to_verify/2507.07209_totani_2025_20gev_halo_excess.md",
        ],
        "cases": results,
    }
    out_path = REPO / "v0.3-prelim" / "data" / "results" / "totani_ceiling_bisection_20270101.json"
    out_path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"WROTE {out_path}")
    print("ALL ASSERTIONS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
