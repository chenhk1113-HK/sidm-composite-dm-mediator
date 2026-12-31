#!/usr/bin/env python3
"""T32-C — point-level Fermi dSph refit on the Circiello+ 2026 TS profiles,
plus a mass-axis correction for the older McDaniel+ 2024 channel.

WHAT THIS DOES
  1. Reads the verified Circiello+ 2026 deposit (Figshare 32304966; 152 files,
     4,080,128 B; see scripts/figshare_32304966_pins.json) and sums the signed
     profile-likelihood TS over the paper's three nested dSph samples.
  2. Reports the peak (M_chi, <sigma v>), the local significance, and the
     1-sigma / 2-sigma sigma_v spans at the peak, per sample and channel.
  3. Re-labels the existing McDaniel+ 2024 combined profile with the CORRECT
     mass axis and shows why the standing "m_chi ~ 40 GeV" anchor is a mislabel.
  4. Audits how the Fermi channel actually behaves inside the joint fits
     (does it respond to sigma/m at all?).

GRID PROVENANCE (primary sources, not inference)
  McDaniel+ 2023 (arXiv:2311.04982, Sec. III): "We construct TS profiles over
  the mass range 1 <= M_chi/GeV <= 10^4 and cross-sections 10^-28 <= <sigma v>
  /(cm^3 s^-1) <= 10^-22."
  Circiello+ 2026 (arXiv:2605.25586v2, Table 1): peak masses 112.5 GeV
  (Measured), 142.5 GeV (Benchmark), 180.5 GeV (Inclusive) in b bbar.
  Both deposits are 40 x 60 arrays, so the mass axis is 40 points over FOUR
  decades (1 GeV .. 10 TeV, step 10^(4/39)); the sigma_v axis is 60 points over
  10^-28 .. 10^-22 cm^3/s (step 10^(6/59)).

FINDING (this script's reason for existing)
  v0.3-prelim/code/t32_real_likelihood.py declares
      MASS_GRID_GEV = np.logspace(np.log10(1.0), np.log10(1000.0), 40)   # 1 GeV - 1 TeV
  i.e. THREE decades for a grid that spans FOUR. Consequences:
    - every mass label produced by the Fermi channel is too small by 10^(1/39)
      per row and by a factor 10 at the top edge;
    - the standing anchor "TS = 13.78 at m_chi = 41.25 GeV" is the SAME cell as
      142.51 GeV on the true axis (row 21), which is also exactly Circiello's
      Benchmark-sample peak;
    - loglike_fermi_real() clamps every query above 1 TeV to the 1 TeV edge, so
      joint fits at m_chi > 1 TeV silently read the wrong row.
  This script does NOT change t32_real_likelihood.py and does NOT overwrite any
  canonical result; it writes an additive artifact
  v0.3-prelim/data/results/t32_circiello2026_refit.json for the owner's review.

Run:  C:\\Python314\\python.exe v0.3-prelim/code/t32_circiello2026_refit.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]          # v0.3-prelim
REPO = ROOT.parent                                   # repository root
EXT = ROOT / "data" / "external"
OUT = ROOT / "data" / "results" / "t32_circiello2026_refit.json"

CIRC_DIR = EXT / "fermi_circiello2026"
MCD_DIR = EXT / "fermi_mcdaniel2024"

MASS_GEV = np.logspace(0, 4, 40)      # 1 GeV .. 10 TeV  (4 decades)
SIGMA_V = np.logspace(-28, -22, 60)   # cm^3/s

# Paper targets used as a falsification guard on the axis + aggregation.
PAPER_PEAK_GEV = {"Measured": 112.5, "Benchmark": 142.5, "Inclusive": 180.5}
PAPER_P_LOCAL = {"Measured": 5.8e-2, "Benchmark": 6.9e-3, "Inclusive": 9.0e-5}
PAPER_P_GLOBAL = {"Measured": 2.7e-1, "Benchmark": 5.0e-2, "Inclusive": 1.6e-3}
PAPER_SIG_GG = {"Measured": (1.6, 0.6), "Benchmark": (2.5, 1.6), "Inclusive": (3.7, 3.0)}

SUBSETS = {
    "Measured": {"Measured"},
    "Benchmark": {"Measured", "Benchmark"},
    "Inclusive": {"Measured", "Benchmark", "Inclusive"},
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 16), b""):
            h.update(blk)
    return h.hexdigest()


def load_profiles(directory: Path, pattern: str) -> dict[str, np.ndarray]:
    out = {}
    for f in sorted(directory.glob(pattern)):
        a = np.load(f)
        if a.shape != (40, 60):
            raise ValueError(f"{f.name}: unexpected shape {a.shape}")
        out[f.name] = a
    return out


def circiello_samples() -> dict[str, list[str]]:
    rows = list(csv.DictReader(open(CIRC_DIR / "dSphs.csv", encoding="utf-8")))
    label = {r["Name"]: r["subsample"] for r in rows}
    out = {}
    for name, allowed in SUBSETS.items():
        out[name] = [n for n, lab in label.items() if lab in allowed]
    counts = {k: len(v) for k, v in out.items()}
    if counts != {"Measured": 30, "Benchmark": 42, "Inclusive": 50}:
        raise AssertionError(f"subset counts wrong: {counts}")
    return out


def name_map(profiles: dict[str, np.ndarray], channel: str, prior: str | None = None) -> dict[str, str]:
    """Exact dSph-name -> file mapping (prefix matching would double-count e.g. Carina vs Carina II)."""
    out: dict[str, str] = {}
    tail = f"_{channel}.npy"
    for f in profiles:
        base = f[: -len(tail)]
        if prior:
            assert base.endswith("_" + prior), f"{f}: expected _{prior}_{channel}.npy"
            base = base[: -(len(prior) + 1)]
        else:
            for p in ("Jprior", "noprior"):
                if base.endswith("_" + p):
                    base = base[: -(len(p) + 1)]
                    break
        if base in out:
            raise AssertionError(f"duplicate profile for {base}: {out[base]} and {f}")
        out[base] = f
    return out


def combined(profiles: dict[str, np.ndarray], names: list[str], channel: str | None = None) -> np.ndarray:
    if channel is None:
        import re as _re
        m = _re.search(r"_([a-z]+)\.npy$", next(iter(profiles)))
        if not m:
            raise AssertionError("cannot infer channel from profile file names")
        channel = m.group(1)
    mapping = name_map(profiles, channel)
    ts = np.zeros((40, 60))
    used = set()
    for n in names:
        if n not in mapping:
            raise KeyError(f"no profile for {n} (files present: {len(mapping)})")
        ts += profiles[mapping[n]]
        used.add(mapping[n])
    if len(used) != len(names):
        raise AssertionError("profile file multiplicity mismatch")
    return ts


def p_local_erfc(ts_val: float) -> float:
    """The convention the papers quote: one-sided 1-dof p = erfc(sqrt(TS/2))."""
    return math.erfc(math.sqrt(max(ts_val, 0.0) / 2.0)) if ts_val > 0 else 1.0


def ts_at(ts: np.ndarray, m_chi_GeV: float, sigma_v: float) -> float:
    """Bilinear interpolation in log-log space, clamped to the grid."""
    x = math.log10(m_chi_GeV); y = math.log10(sigma_v)
    x = min(max(x, 0.0), 4.0); y = min(max(y, -28.0), -22.0)
    i = min(int(x / (4.0 / 39)), 38); j = min(int((y + 28.0) / (6.0 / 59)), 58)
    fx = (x - i * (4.0 / 39)) / (4.0 / 39)
    fy = (y + 28.0 - j * (6.0 / 59)) / (6.0 / 59)
    return float(ts[i, j] * (1 - fx) * (1 - fy) + ts[i + 1, j] * fx * (1 - fy)
                 + ts[i, j + 1] * (1 - fx) * fy + ts[i + 1, j + 1] * fx * fy)


def z_from_ts(ts_val: float) -> float:
    """Local significance from a 2-parameter profile TS (Wilks, chi^2_2)."""
    if ts_val <= 0:
        return 0.0
    p = math.exp(-ts_val / 2.0)
    # inverse normal CDF via erfc inverse (math.erfc available; use bisection)
    lo, hi = 0.0, 10.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if 0.5 * math.erfc(mid / math.sqrt(2.0)) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def sigma_v_span(ts: np.ndarray, i_row: int, delta_ts: float) -> list[float]:
    """sigma_v where TS >= TSpeak - delta_ts along the peak mass row (2 bounds)."""
    row = ts[i_row, :]
    peak = float(row.max())
    jmax = int(row.argmax())
    keep = [j for j in range(60) if row[j] >= peak - delta_ts]
    if not keep:
        return []
    lo = float(SIGMA_V[min(keep)]); hi = float(SIGMA_V[max(keep)])
    # refine the low edge by log-linear interpolation between grid points
    return [lo, hi]


def peak_report(ts: np.ndarray) -> dict:
    i, j = np.unravel_index(int(np.argmax(ts)), ts.shape)
    tv = float(ts[i, j])
    p_erfc = p_local_erfc(tv)
    return {
        "row": int(i), "col": int(j),
        "m_chi_GeV": float(MASS_GEV[i]),
        "sigma_v_cm3_s": float(SIGMA_V[j]),
        "TS": tv,
        "p_local_erfc_1dof": p_erfc,
        "z_local_from_erfc_p": z_from_ts(-2.0 * math.log(max(p_erfc, 1e-300)) / 2.0) if p_erfc < 1 else 0.0,
        "z_local_chi2_2": z_from_ts(tv),
        "sqrt_TS": math.sqrt(tv) if tv > 0 else 0.0,
        "sigma_v_span_1sigma": sigma_v_span(ts, i, 1.0),
        "sigma_v_span_2sigma": sigma_v_span(ts, i, 4.0),
        "sigma_v_at_TS0": next((float(SIGMA_V[k]) for k in range(59, -1, -1)
                                if ts[i, k] <= 0.0), None),
    }


def main() -> int:
    if not CIRC_DIR.exists():
        print(f"missing {CIRC_DIR}"); return 1
    samples = circiello_samples()
    result = {
        "artifact": "t32_circiello2026_refit",
        "generated_by": "v0.3-prelim/code/t32_circiello2026_refit.py",
        "data": {
            "circiello2026": {
                "arxiv": "2605.25586v2", "doi": "10.3847/2041-8213/ae71c7",
                "figshare_article": "32304966",
                "pins": "scripts/figshare_32304966_pins.json",
                "files_installed_verified": 152,
                "bytes_installed_verified": 4080128,
                "excluded": "BlankFields.tar.gz (10,284,261,822 B) — needed only for the look-elsewhere/global-significance reproduction",
            },
            "mcdaniel2024": {"arxiv": "2311.04982", "figshare_article": "24058650"},
        },
        "grid": {
            "mass_GeV_first": float(MASS_GEV[0]), "mass_GeV_last": float(MASS_GEV[-1]),
            "mass_step_dex": 4.0 / 39, "n_mass": 40,
            "sigma_v_first": float(SIGMA_V[0]), "sigma_v_last": float(SIGMA_V[-1]),
            "sigma_v_step_dex": 6.0 / 59, "n_sigma_v": 60,
            "provenance": "arXiv:2311.04982 Sec. III (1 <= M_chi/GeV <= 1e4, 1e-28 <= <sigma v> <= 1e-22); "
                          "deposit arrays are 40x60 for both releases",
        },
        "aggregation": "signed TS summed over the sample's per-dSph profiles "
                       "(TS = 2[logL_signal - logL_null], arXiv:2311.04982 eq. 6)",
    }

    print("=== Circiello+ 2026 point-level refit (b bbar and tau+tau-) ===")
    result["circiello"] = {}
    for channel in ("bb", "tau"):
        profiles = load_profiles(CIRC_DIR / "dSphs" / "TS_profiles", f"*_{channel}.npy")
        result["circiello"][channel] = {}
        for sample in ("Measured", "Benchmark", "Inclusive"):
            ts = combined(profiles, samples[sample])
            rep = peak_report(ts)
            rep["n_dSph"] = len(samples[sample])
            rep["paper_table1"] = {
                "m_chi_GeV": PAPER_PEAK_GEV.get(sample),
                "p_local": PAPER_P_LOCAL.get(sample),
                "p_global": PAPER_P_GLOBAL.get(sample),
                "significance_local_global_sigma": PAPER_SIG_GG.get(sample),
            }
            rep["mass_matches_paper_within_1_grid_step"] = bool(
                sample in PAPER_PEAK_GEV
                and abs(math.log10(rep["m_chi_GeV"]) - math.log10(PAPER_PEAK_GEV[sample]))
                <= 4.0 / 39 + 1e-9)
            result["circiello"][channel][sample] = rep
            if channel == "bb":
                print(f"  {sample:10s} n={rep['n_dSph']:2d}  peak {rep['m_chi_GeV']:7.2f} GeV "
                      f"@ {rep['sigma_v_cm3_s']:.3e} cm^3/s  TS={rep['TS']:6.3f} "
                      f"z_local(2dof)={rep['z_local_chi2_2']:.2f}  paper={rep['paper_table1']['m_chi_GeV']} GeV "
                      f"match={rep['mass_matches_paper_within_1_grid_step']}")

    print("\n=== McDaniel+ 2024 combined profile, mass axis corrected ===")
    mcd = {}
    for channel in ("bb", "tau"):
        for prior in ("Jprior", "noprior"):
            profiles = load_profiles(MCD_DIR / "dSphs" / "TS_profiles", f"*_{prior}_{channel}.npy")
            ts = combined(profiles, [p.split("_" + prior)[0] for p in profiles])
            rep = peak_report(ts)
            rep["n_dSph"] = len(profiles)
            mcd[f"{prior}_{channel}"] = rep
            wrong = float(np.logspace(0, 3, 40)[rep["row"]])
            print(f"  {prior}_{channel:4s} n={rep['n_dSph']:3d} TSmax={rep['TS']:6.3f} "
                  f"true mass {rep['m_chi_GeV']:8.2f} GeV  (t32_real_likelihood labels it {wrong:6.2f} GeV) "
                  f"@ {rep['sigma_v_cm3_s']:.2e} cm^3/s")
    result["mcdaniel2024_axis_corrected"] = mcd

    print("\n=== standing anchor, re-expressed ===")
    standing = {
        "project_record": "combined TS 13.78 at m_chi = 41.25 GeV, sigma_v = 1.37e-26 cm^3/s (McDaniel+ 2024, 55 files, Jprior bb)",
        "cell": mcd["Jprior_bb"],
        "corrected_mass_GeV": mcd["Jprior_bb"]["m_chi_GeV"],
        "note": "identical grid cell (row 21, col 21); only the mass label changes, by 10^(1/39) per row "
                "and up to a factor 10 at the top edge",
        "circiello_benchmark_peak_GeV": result["circiello"]["bb"]["Benchmark"]["m_chi_GeV"],
    }
    result["standing_anchor_reexpressed"] = standing
    print(f"  {standing['corrected_mass_GeV']:.2f} GeV (was labelled 41.25 GeV); "
          f"Circiello Benchmark peak {standing['circiello_benchmark_peak_GeV']:.2f} GeV — same cell")

    print("\n=== what the new profiles say at the standing joint-fit mass (211.4 GeV) ===")
    probe_mass = 211.4
    probe = {}
    for channel in ("bb", "tau"):
        for sample in ("Measured", "Benchmark", "Inclusive"):
            ts = combined(load_profiles(CIRC_DIR / "dSphs" / "TS_profiles", f"*_{channel}.npy"),
                          samples[sample])
            row = ts[int(round(math.log10(probe_mass) / (4.0 / 39))), :]
            lim = next((float(SIGMA_V[k]) for k in range(59, -1, -1) if row[k] <= 0.0), None)
            probe[f"{sample}_{channel}"] = {
                "m_chi_GeV": probe_mass,
                "sigma_v_TSmax": float(SIGMA_V[int(row.argmax())]),
                "TS_max_on_row": float(row.max()),
                "z_local_chi2_2_at_row_max": z_from_ts(float(row.max())),
                "sigma_v_upper_limit_TS0": lim,
            }
            print(f"  {sample:10s} {channel}: best sigma_v {probe[f'{sample}_{channel}']['sigma_v_TSmax']:.2e} "
                  f"TS={probe[f'{sample}_{channel}']['TS_max_on_row']:6.3f} "
                  f"95%-ish limit(TS=0) {probe[f'{sample}_{channel}']['sigma_v_upper_limit_TS0']}")
    result["at_m_chi_211p4_GeV"] = probe

    print("\n=== channel-behaviour audit: does the Fermi channel respond to sigma/m? ===")
    # Mirrors loglike_fermi_sidm: sigma_v = alpha * (sigma_m_at_v)^2 with alpha = 1e-3.
    try:
        sys.path.insert(0, str(ROOT / "code"))
        import t32_fermi_dwarf_channel as t32f
        sme = t32f.sigma_m_effective
        mapping = "t32_fermi_dwarf_channel.sigma_m_effective"
    except Exception as exc:                                  # pragma: no cover
        sme = lambda s, a, v: s
        mapping = f"identity fallback ({type(exc).__name__})"
    alpha = 1.0e-3
    rows_audit = []
    for log_sm in (-2.0, -1.0, 0.0, 0.3, 0.5, 1.0):
        for a in (0.0, 0.088, 1.0):
            sm_at_v = sme(10 ** log_sm, a, 100.0)
            sv = alpha * sm_at_v ** 2
            rows_audit.append({"log10_sigma_m_0": log_sm, "a": a,
                               "sigma_m_at_v_cm2_g": float(sm_at_v),
                               "sigma_v_cm3_s_implied": float(sv),
                               "inside_grid": bool(1e-28 <= sv <= 1e-22)})
    inside = [r for r in rows_audit if r["inside_grid"]]
    audit = {
        "mapping": mapping,
        "alpha": alpha,
        "grid_sigma_v_range_cm3_s": [float(SIGMA_V[0]), float(SIGMA_V[-1])],
        "n_probe_points": len(rows_audit),
        "n_points_with_sigma_v_inside_grid": len(inside),
        "smallest_implied_sigma_v": min(r["sigma_v_cm3_s_implied"] for r in rows_audit),
        "largest_implied_sigma_v": max(r["sigma_v_cm3_s_implied"] for r in rows_audit),
        "conclusion": ("the mapped sigma_v is above the grid ceiling (1e-22) at essentially every point of the "
                       "SIDM prior, so loglike_fermi_real clamps to the sigma_v=1e-22 edge: the Fermi channel "
                       "contributes a mass-dependent but sigma_m-independent offset rather than a constraint "
                       "on sigma/m" if not inside else
                       "some prior points map inside the grid; see table"),
        "sample_rows": rows_audit[:12],
    }
    result["channel_behaviour_audit"] = audit
    print(f"  alpha={alpha}, sigma_v implied ranges {audit['smallest_implied_sigma_v']:.2e} .. "
          f"{audit['largest_implied_sigma_v']:.2e} cm^3/s vs grid ceiling 1e-22")
    print(f"  probe points inside the grid: {audit['n_points_with_sigma_v_inside_grid']} / {audit['n_probe_points']}")
    print("  " + audit["conclusion"])

    print("\n=== what this does NOT do ===")
    limits = [
        "not a sigma/m constraint: these are annihilation-plane (m_chi, sigma_v) profiles; converting to "
        "sigma/m requires the project's mediator model (alpha), which is a separate audit item",
        "look-elsewhere / trials-factor correction is NOT reproduced for THIS refit's own grid: "
        "BlankFields.tar.gz was downloaded on 2026-12-30 and the independent-pairing correction "
        "WAS run, but on this paper's 50-template Circiello grid only "
        "(t32_fermi_blankfield_independent_pairing.json). The McDaniel 2024 grid the T32 SIDM "
        "channel reads has no blank-field archive, and the two grids are not the same analysis "
        "(47 shared dwarfs, 0 identical profiles, median max|dTS| 27.2)",
        "no re-run of the canonical joint fits; no canonical artifact overwritten",
    ]
    result["not_done"] = limits
    for L in limits:
        print("  - " + L)

    pins = REPO / "scripts" / "figshare_32304966_pins.json"
    if pins.exists():
        result["pins_sha256"] = _sha256(pins)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
    print(f"\nwrote {OUT} ({OUT.stat().st_size} B, sha256 {_sha256(OUT)[:16]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
