"""t41_v10 — dwarf-core scan: does the canonical low-velocity rise predict dwarf cores
or dwarf core-COLLAPSE, under the two collapse-timescale conventions on this host?

Context (owner decision 2026-11-27, item 2 "test"): t41_v08/t41_v09 established that the
canonical sigma_eff(v) curve rises steeply at dwarf velocities (resonance V_TARGET_KMS =
29.4 km/s, sigma_1 = 4.4 km/s, plus a (v/100)^-1.93 background). The paper already knows
the Bayesian tension with Horigome+ 2025 (sigma_eff 0.25-0.87 vs 0.2 ceiling at v=9-40).
The open question is MORPHOLOGY: the existing v192_dsph_gravothermal_sweep (Balberg+ 2002
t_core normalization) says all 8 representative dSph/UFD halos gravothermal-collapse
within a Hubble time (t_core = 0.25-2.08 Gyr) — 'collapse where none is observed'.
BaryonicPSIDM's OWN collapse timescale (t_cb, validated against their simulations in
t41_v08 Validation B0) carries a different prefactor. This scan runs the SAME pinned
halo parameters through BOTH conventions plus the gated parametric core model and asks
which verdict survives.

No new free parameters: every halo M/c/r_s/rho_s/V_max is read verbatim from
v192_dsph_gravothermal_sweep.json; sigma(v) is scripts/canonical_numbers.sigma_m_canonical_gaussian
(live pairing); t_cb and profiles are the vendored BaryonicPSIDM machinery.

Conventions declared up front:
- age = 10.0 Gyr (z~2 formation; sensitivity 8/10/13 shown for Fornax).
- Collapse-time convention A: the sweep's Balberg+ t_core (project paper convention).
- Collapse-time convention B: CB t_cb (upstream-validated, used by t41_v08 B0 / t41_v09).
- Core metric: radius where rho_DM falls to half its central peak (isothermal-fit
  convention, same as t41_v09). TAU_CAP = 0.4 = parametric-model validity ceiling;
  beyond it the model saturates and is used only to flag 'collapse regime'.
- tau convention caveat: CB t_cb and the paper's t_rc differ by ~60x in prefactor
  (t41_v09 sanity check); tau values are therefore NOT comparable across conventions,
  only collapse/no-collapse within a convention.
"""
from __future__ import annotations
import importlib
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "third_party" / "BaryonicPSIDM" / "lib"))

import warnings
warnings.filterwarnings("ignore")

cn = importlib.import_module("canonical_numbers")
m8 = importlib.import_module("t41_v08_lensggsl_baryonic_psidm_channel")
from parametricCoredDZ import rhoDZcore_cal  # vendored, patched

AGE_GYR = 10.0
TAU_CAP = 0.4
R_GRID = np.logspace(math.log10(0.01), math.log10(150.0), 900)

SWEEP = REPO / "v0.3-prelim" / "data" / "results" / "v192_dsph_gravothermal_sweep.json"
OUT = REPO / "v0.3-prelim" / "data" / "results" / "t41_v10_dwarf_core_scan.json"

# Observed-structure anchors (declared, with sources as used by this repo):
#   Fornax: diffuse DM core r_c ~ 1 kpc (Walker+ 2009 / Read+ 2019 / Hayashi+ 2020, as
#     cited in PAPER_V1_DRAFT §9.12-adjacent text). No collapse observed.
#   Draco, Carina, UMi, Sculptor, Segue1: no core-collapse or high central density
#     observed; Draco classically cuspy-to-mild-core, no sign of gravothermal contraction.
#   Carina 2.0e9 c=20 from registry line 118 (TO VERIFY tag on the registry row).
OBS_STATUS = {
    "Fornax": "DM core r_c ~ 1 kpc observed (Walker+2009/Read+2019/Hayashi+2020); no collapse",
    "Draco": "no collapse; classically cuspy/mild core; no high central density reported",
    "Carina": "no collapse reported",
    "Sculptor": "cored kinematics reported in the literature; no collapse",
    "Ursa Minor": "no collapse reported",
    "Segue 1": "no collapse reported",
    "Leo T": "no collapse reported",
    "Retina II": "no collapse reported",
    "Horologium": "no collapse reported",
    "Reticulum II": "no collapse reported",
}


def core_radius(rho):
    peak = float(np.max(rho))
    half = peak / 2.0
    idx = np.where(rho >= half)[0]
    i = int(idx[-1])
    if i + 1 < len(rho):
        f = (rho[i] - half) / max(rho[i] - rho[i + 1], 1e-300)
        return float(R_GRID[i] + f * (R_GRID[i + 1] - R_GRID[i]))
    return float(R_GRID[i])


def main():
    sweep = json.load(open(SWEEP, encoding="utf-8"))
    halos = sweep["dsph_halos"]
    rows = {}
    for name, h in sorted(halos.items()):
        halo = h["halo"]
        M200 = float(halo["M_halo"])
        c200 = float(halo["c"])
        rho_s = float(h["rho_s_Msun_per_pc3"]) * 1e9      # Msun/kpc^3
        r_s = float(h["r_s_pc"]) / 1000.0                 # kpc
        v_use = float(h["V_max_nfw_kms"])                 # sweep's self-consistent velocity

        sigma_m = cn.sigma_m_canonical_gaussian(v_use)    # live pair, particle level
        sigma_eff = cn.F_H_CANONICAL ** 2 * sigma_m

        # convention A: project/Balberg t_core (from the pinned sweep)
        t_core_A = float(h["t_core_balberg_Gyr"]) if "t_core_balberg_Gyr" in h else float(h["t_core_Gyr"])
        tau_A = AGE_GYR / t_core_A
        # Convention A2: same Balberg normalization evaluated at HALO level, with the
        # velocity-matched replacement: A1 fed the ARCHIVED particle-level sigma/m
        # (sigma_m_paper_convention_cm2_per_g, evaluated at V_max_obs by the sweep);
        # A2 feeds instead the framework's live halo-level sigma_eff_canonical AT THE
        # SAME V_max_obs, so the multiplier sigma_m_arch(Vobs)/sigma_eff(Vobs) is a
        # pure level conversion (t_core ~ 1/sigma strictly). NOTE: the multiplier is
        # halo-dependent in principle; measured constant 11.34 (= 1/f_H_live^2) because
        # the archived and live particle curves coincide at dwarf velocities (they differ
        # only at high v where the Gaussian falls and the power law does not). Verified
        # per halo in the mult column. Earlier drafts divided instead of multiplying
        # (t_core ~ 1/sigma means smaller sigma_eff -> LONGER t_core) and evaluated
        # sigma_eff at V_max_nfw; both corrected 2026-11-27.
        sigma_eff_obs = cn.F_H_CANONICAL ** 2 * cn.sigma_m_canonical_gaussian(halo["V_max_obs"])
        sigma_m_arch = float(h["sigma_m_paper_convention_cm2_per_g"])
        a2_multiplier = sigma_m_arch / sigma_eff_obs
        t_core_A2 = t_core_A * a2_multiplier   # t_core ~ 1/sigma: smaller sigma_eff -> LONGER t_core
        tau_A2 = AGE_GYR / t_core_A2

        # convention B: CB t_cb (DM-only: baryons ~0 at dSph scale; declared)
        t_cb_B = m8.t_cb_gyr(sigma_eff, rho_s, r_s, 0.0, 1.0)
        tau_B = AGE_GYR / t_cb_B if math.isfinite(t_cb_B) else 0.0

        # gated parametric core at tau = min(tau_B, TAU_CAP)
        tau_run = min(tau_B, TAU_CAP)
        prof = rhoDZcore_cal(
            M200, 0.0, R_GRID, rho_s, c200, r_s, tau_run,
            0.0, 1.0, rho_s, r_s,
        )
        prof = np.asarray(prof, dtype=float)
        prof = prof[np.isfinite(prof) & (prof > 0)]
        if len(prof) < 50:
            rows[name] = {"error": "profile degenerate", "tau_B": tau_B}
            continue
        r_core = core_radius(prof)

        rows[name] = {
            "M200_Msun": M200, "c200": c200,
            "rho_s_Msun_kpc3": rho_s, "r_s_kpc": r_s,
            "V_max_nfw_kms": v_use,
            "sigma_m_live_pair_cm2g": sigma_m,
            "sigma_eff_cm2g": sigma_eff,
            "t_core_balberg_Gyr": t_core_A, "tau_balberg": tau_A,
            "collapse_A_within_age": bool(tau_A >= 1.0),
            "t_core_balberg_sigmaeff_Gyr": t_core_A2, "tau_balberg_sigmaeff": tau_A2,
            "sigma_eff_at_Vmax_obs_cm2g": sigma_eff_obs, "a2_multiplier": a2_multiplier,
            "collapse_A2_within_age": bool(tau_A2 >= 1.0),
            "t_cb_CB_Gyr": t_cb_B, "tau_CB": tau_B,
            "collapse_B_within_age": bool(tau_B >= 1.0),
            "tau_used_for_profile": tau_run,
            "model_saturated_at_tau_cap": bool(tau_B > TAU_CAP),
            "r_core_predicted_kpc": r_core,
            "r_core_over_r_s": r_core / r_s,
            "observed": OBS_STATUS.get(name, "no structure anchor in repo"),
        }

    n = len(rows)
    collapseA = sum(1 for r in rows.values() if r.get("collapse_A_within_age"))
    collapseA2 = sum(1 for r in rows.values() if r.get("collapse_A2_within_age"))
    collapseB = sum(1 for r in rows.values() if r.get("collapse_B_within_age"))
    sat = sum(1 for r in rows.values() if r.get("model_saturated_at_tau_cap"))
    ratio = [r["t_cb_CB_Gyr"] / r["t_core_balberg_Gyr"] for r in rows.values()
             if "t_cb_CB_Gyr" in r and "t_core_balberg_Gyr" in r]

    # Fornax age sensitivity under convention B
    fornax_age = []
    f = rows.get("Fornax", {})
    for age in (8.0, 10.0, 13.0):
        if "t_cb_CB_Gyr" in f:
            fornax_age.append({"age_Gyr": age, "tau_CB": age / f["t_cb_CB_Gyr"],
                               "collapse_within_age": age >= f["t_cb_CB_Gyr"]})

    verdict = {
        "convention_A1_balberg_particle_sigma": f"{collapseA}/{n} halos collapse within {AGE_GYR} Gyr "
                                                "(reproduces the pinned sweep verdict)",
        "convention_A2_balberg_halo_sigmaeff": f"{collapseA2}/{n} halos collapse within {AGE_GYR} Gyr "
                                               "(same normalization, velocity-matched sigma_eff input; per-halo multipliers in rows)",
        "convention_B_CB_halo_sigmaeff": f"{collapseB}/{n} halos collapse within {AGE_GYR} Gyr",
        "t_cb_over_t_core_range": [min(ratio), max(ratio)] if ratio else None,
        "model_saturated_count": sat,
        "headline": ("the dSph collapse tension is CONVENTION-DEPENDENT on two axes at once: "
                     "which cross section enters the collapse rate (particle sigma/m vs halo "
                     "sigma_eff) and which timescale normalization (Balberg vs CB). "
                     "State all three readings, never one alone."),
    }
    out = {
        "date": "2026-11-27",
        "script": "t41_v10_dwarf_core_scan",
        "purpose": "dwarf-core/collapse test of the canonical low-velocity rise under two "
                   "collapse-timescale conventions (owner decision item 2)",
        "age_gyr": AGE_GYR,
        "tau_cap": TAU_CAP,
        "halos": rows,
        "fornax_age_sensitivity_B": fornax_age,
        "verdict": verdict,
        "limitations": [
            "CB-vs-Balberg prefactor discrepancy ~ documented in t41_v09 sanity "
            "(t_cb(sigma=1)=48 Gyr vs paper t_rc=0.8 Gyr, ratio 60); tau values are "
            "not comparable across conventions.",
            "rhoDZcore_cal is calibrated to cluster-side benchmarks (Validation D "
            "10-14%); dwarf extrapolation declared.",
            "baryons omitted in the profiles (baryon_on=False): at dSph scale M_b/M_200 "
            "~ 1e-3 - 1e-2, below the eta_phi gate's sensitivity; eta_phi ~ 0 there.",
            "observed-status column is a literature posture, not a repo-fitted measurement.",
        ],
    }
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"{'halo':<14}{'v':>6}{'sig_eff':>9}{'mult':>7}{'tA1':>7}{'tA2':>8}{'tB_Gyr':>9}"
          f"{'tauB':>8}{'r_core_kpc':>11}  collapse A1/A2/B")
    for name, r in sorted(rows.items()):
        if "error" in r:
            print(f"{name:<14} ERROR {r['error']}")
            continue
        print(f"{name:<14}{r['V_max_nfw_kms']:>6.1f}{r['sigma_eff_cm2g']:>9.3f}"
              f"{r['a2_multiplier']:>7.1f}"
              f"{r['t_core_balberg_Gyr']:>7.2f}{r['t_core_balberg_sigmaeff_Gyr']:>8.1f}"
              f"{r['t_cb_CB_Gyr']:>9.1f}{r['tau_CB']:>8.2f}"
              f"{r['r_core_predicted_kpc']:>11.2f}  "
              f"{'Y' if r['collapse_A_within_age'] else 'N'}/"
              f"{'Y' if r['collapse_A2_within_age'] else 'N'}/"
              f"{'Y' if r['collapse_B_within_age'] else 'N'}")
    print(json.dumps(verdict, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
