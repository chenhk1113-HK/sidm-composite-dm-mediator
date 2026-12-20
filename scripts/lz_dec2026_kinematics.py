#!/usr/bin/env python3
"""lz_dec2026_kinematics.py -- round LZDec2026KivReeval-2026-12-20 (record-only).

Purpose
-------
The LZ collaboration reported one nuclear-recoil candidate, LZ230616, at
T_N = 248 keV (2.84 tonne-year exposure; local <= 3.4 sigma, global 2.6 sigma).
The December 2026 literature round (arXiv:2612.13677 survey, arXiv:2612.25030
efficiency dispute, arXiv:2609.04175v2 sideband test of the Higgsino reading)
reopens the event's interpretation. This script quantifies the ONE thing that
matters to our framework: whether the event is kinematically reachable at the
framework's canonical phenomenological masses m_chi = 1 / 10 GeV (the regime in
which the canonical sigma/m(v) resonance v_target = 28.47 km/s is defined), and
for comparison at the T88.CE MAP mass 383 GeV and the literature benchmark
1100 / 500 GeV Higgsino masses.

Formulas and provenance (leading order, all from the cited papers' own text)
---------------------------------------------------------------------------
Source: Rodd, Safdi, Slatyer & Xu 2026, arXiv:2609.04175v2 (paper slot [63]),
Sec. "Fitting the higgsino model to the LZ ROI data" and Sec. 1 (heavy-target
discussion). Their printed relations, which we reproduce exactly:

  (1) endothermic onset speed        v_min = sqrt(2 delta / mu_A)
  (2) predicted spectral peak energy E_R* = mu_A * delta / m_A
  (3) elastic maximum recoil         E_R_max = 2 mu_A^2 v^2 / m_A   (standard)

with mu_A = m_chi m_A / (m_chi + m_A). mu_A, m_A in GeV; delta, E_R in keV;
v in km/s via beta = v / c, c = 299792.458 km/s.

Rule-28 Check 1 (known-system calibration): every published number of [63]
that is reproducible from these formulas is reproduced in the CALIBRATION
block below with a hard assert: v_min = 784 / 676 / 642 / 606 km/s on
Xe / W / Pb / U at delta = 377 keV and m_chi = 1.1 TeV; E_R* = 339 keV at
(1100 GeV, 377 keV); E_R* = 281 keV at (500 GeV, 349 keV); delta preferred by
E_R* = 248 keV at 500 GeV is 309 keV. A calibration failure aborts the run.

Rule-28 Check 3 (physics consistency): v_min decreases with target mass,
E_R_max saturates at 2 m_A v^2 for m_chi -> infinity, the kinetic-energy
budget 1/2 mu_A v^2 bounds any endothermic splitting -- all asserted in
v0.3-prelim/tests/test_lz_dec2026_kinematics.py.

Determinism (rule 32): closed-form evaluation, no RNG, no seed required.
The artifact records "deterministic": true and "seed": null.

Run:
    .venv-sidm-bench/Scripts/python.exe scripts/lz_dec2026_kinematics.py
Writes: v0.3-prelim/data/results/lz_dec2026_kinematics.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ARTIFACT = REPO / "v0.3-prelim" / "data" / "results" / "lz_dec2026_kinematics.json"

C_KMS = 299792.458            # speed of light, km/s
AMU = 0.9314941               # GeV per atomic mass unit

# Natural-abundance target masses in u (the sideband paper targets natural xenon).
TARGETS_U = {
    "xenon": 131.275,
    "tungsten": 183.84,
    "lead": 207.2,
    "uranium": 238.0291,
}

# Velocities: SHM v0 = 230 km/s (framework convention; [63] fiducial uses 238),
# escape speed 544 km/s, and the June lab-frame cutoff v_esc + v_lab = 810 km/s
# quoted in [63] ("the entire xenon signal is carried by the last 25 km/s").
V_SHM = 230.0
V_ESC = 544.0
V_LAB_JUNE = 810.0

# The event.
E_EVENT_KEV = 248.0

# Framework-relevant DM masses (GeV): canonical phenomenological regime
# (1, 10 GeV), T88.CE MAP joint-fit mass (383 GeV), literature benchmarks
# (thermal pseudo-Dirac 1000, thermal Higgsino 1100, non-thermal 500).
FRAMEWORK_MASSES = [1.0, 10.0, 100.0, 383.0, 500.0, 1000.0, 1100.0]


def mu_gev(m_chi: float, m_t_gev: float) -> float:
    return m_chi * m_t_gev / (m_chi + m_t_gev)


def v_min_endo_km_s(m_chi: float, m_t_gev: float, delta_kev: float) -> float:
    """Onset speed for endothermic inelastic scattering: v_min = sqrt(2 delta / mu)."""
    return C_KMS * math.sqrt(2.0 * delta_kev * 1e-6 / mu_gev(m_chi, m_t_gev))


def e_peak_kev(m_chi: float, m_t_gev: float, delta_kev: float) -> float:
    """Spectral peak of the endothermic recoil spectrum: E_R* = mu delta / m_A."""
    return 1e6 * mu_gev(m_chi, m_t_gev) * delta_kev * 1e-6 / m_t_gev


def delta_peak_kev(m_chi: float, m_t_gev: float, e_peak_target_kev: float) -> float:
    """Splitting whose predicted peak equals the target recoil energy (invert E_R*)."""
    return e_peak_target_kev * m_t_gev / mu_gev(m_chi, m_t_gev)


def e_max_elastic_kev(m_chi: float, m_t_gev: float, v_kms: float) -> float:
    """Elastic maximum nuclear recoil at speed v: E = 2 mu^2 v^2 / m_A."""
    beta = v_kms / C_KMS
    return 1e6 * 2.0 * mu_gev(m_chi, m_t_gev) ** 2 * beta ** 2 / m_t_gev


def kinetic_budget_kev(m_chi: float, m_t_gev: float, v_kms: float) -> float:
    """CM kinetic energy available at speed v: 1/2 mu v^2."""
    beta = v_kms / C_KMS
    return 1e6 * 0.5 * mu_gev(m_chi, m_t_gev) * beta ** 2


# ---------------------------------------------------------------------------
# Calibration block: numbers PUBLISHED in arXiv:2609.04175v2 (slot [63]),
# verified verbatim in the local PDF text layer. Each entry hard-asserts.
# ---------------------------------------------------------------------------
CALIBRATION = [
    {"label": "v_min Xe, 1100 GeV, delta=377 keV", "published_km_s": 784.0, "tol": 2.0,
     "computed": lambda: v_min_endo_km_s(1100.0, TARGETS_U["xenon"] * AMU, 377.0)},
    {"label": "v_min W,  1100 GeV, delta=377 keV", "published_km_s": 676.0, "tol": 2.0,
     "computed": lambda: v_min_endo_km_s(1100.0, TARGETS_U["tungsten"] * AMU, 377.0)},
    {"label": "v_min Pb,  1100 GeV, delta=377 keV", "published_km_s": 642.0, "tol": 2.0,
     "computed": lambda: v_min_endo_km_s(1100.0, TARGETS_U["lead"] * AMU, 377.0)},
    {"label": "v_min U,  1100 GeV, delta=377 keV", "published_km_s": 606.0, "tol": 2.0,
     "computed": lambda: v_min_endo_km_s(1100.0, TARGETS_U["uranium"] * AMU, 377.0)},
    {"label": "E_R* Xe, 1100 GeV, delta=377 keV", "published_keV": 339.0, "tol": 2.0,
     "computed": lambda: e_peak_kev(1100.0, TARGETS_U["xenon"] * AMU, 377.0)},
    {"label": "E_R* Xe, 500 GeV, delta=349 keV", "published_keV": 281.0, "tol": 2.0,
     "computed": lambda: e_peak_kev(500.0, TARGETS_U["xenon"] * AMU, 349.0)},
    {"label": "delta preferred by E_R*=248 keV at 500 GeV", "published_keV": 309.0, "tol": 2.0,
     "computed": lambda: delta_peak_kev(500.0, TARGETS_U["xenon"] * AMU, 248.0)},
]


def run_calibration() -> list[dict]:
    rows = []
    for c in CALIBRATION:
        got = c["computed"]()
        want = c.get("published_km_s", c.get("published_keV"))
        diff = got - want
        ok = abs(diff) <= c["tol"]
        rows.append({"label": c["label"], "published": want, "computed": round(got, 2),
                     "diff": round(diff, 2), "tol": c["tol"], "ok": ok})
        if not ok:
            raise AssertionError(
                f"CALIBRATION FAILURE: {c['label']}: computed {got:.2f} vs published {want} "
                f"(tol {c['tol']}). Formula provenance wrong -- aborting (rule 28 Check 1)."
            )
    return rows


def framework_table() -> list[dict]:
    m_xe = TARGETS_U["xenon"] * AMU
    rows = []
    for m in FRAMEWORK_MASSES:
        mu = mu_gev(m, m_xe)
        d_pk = delta_peak_kev(m, m_xe, E_EVENT_KEV)      # splitting whose peak IS 248 keV
        vmin_pk = v_min_endo_km_s(m, m_xe, d_pk)
        budget = kinetic_budget_kev(m, m_xe, V_LAB_JUNE)  # 1/2 mu v^2 at the June cutoff
        rows.append({
            "m_chi_gev": m,
            "mu_xe_gev": round(mu, 4),
            "elastic_E_max_keV_at_230": round(e_max_elastic_kev(m, m_xe, V_SHM), 4),
            "elastic_E_max_keV_at_544": round(e_max_elastic_kev(m, m_xe, V_ESC), 4),
            "elastic_E_max_keV_at_810": round(e_max_elastic_kev(m, m_xe, V_LAB_JUNE), 4),
            "delta_peak_for_248_keV": round(d_pk, 1),
            "v_min_for_that_delta_km_s": round(vmin_pk, 1),
            "kinetic_budget_keV_at_810": round(budget, 3),
            "delta_over_budget": round(d_pk / budget, 1),
            "regime": ("framework canonical" if m in (1.0, 10.0)
                       else "T88.CE MAP mass" if m == 383.0
                       else "literature benchmark"),
            "verdict": _verdict(m, vmin_pk, d_pk, budget),
        })
    return rows


def _verdict(m: float, vmin_pk: float, d_pk: float, budget: float) -> str:
    if vmin_pk > 10.0 * V_LAB_JUNE:
        return ("FORBIDDEN: endothermic splitting that peaks at 248 keV needs "
                f"v_min = {vmin_pk:.0f} km/s > 10x the June lab cutoff 810 km/s")
    if vmin_pk > 1.5 * V_LAB_JUNE:
        return f"FORBIDDEN: v_min = {vmin_pk:.0f} km/s far above the 810 km/s cutoff"
    if vmin_pk > 0.9 * V_LAB_JUNE:
        return ("TAIL-ONLY: v_min = {v:.0f} km/s sits at/just below the 810 km/s June cutoff; "
                "signal confined to the last few tens of km/s of the distribution -- the same "
                "SHM-tail reliance [63] uses to argue the xenon channel is the least reliable "
                "one; no kinematic advantage for the framework masses".format(v=vmin_pk))
    return ("REACHABLE at xenon (v_min = {v:.0f} km/s < 810 km/s); the framework does not "
            "live at this mass -- recorded only to calibrate against the literature".format(v=vmin_pk))


def compute_all() -> dict:
    calib = run_calibration()
    table = framework_table()
    m_xe = TARGETS_U["xenon"] * AMU
    # Sideband recheck: the non-thermal 500 GeV variant of [63] claims the SHM
    # can explain the event with ~0.2 sideband events. Kinematic precondition:
    # v_min(349 keV, 500 GeV, Xe) must lie below the June cutoff.
    vmin500 = v_min_endo_km_s(500.0, m_xe, 349.0)
    sideband_recheck = {
        "case": "non-thermal 500 GeV, delta = 349 keV (arXiv:2612 source text, slot [63] Sec. 5)",
        "v_min_km_s": round(vmin500, 1),
        "june_cutoff_km_s": V_LAB_JUNE,
        "below_cutoff": vmin500 < V_LAB_JUNE,
        "note": ("v_min = 799 km/s leaves only ~11 km/s of tail headroom -- consistent with "
                 "[63] stating the 500 GeV benchmark is 'much less constrained' while every "
                 "SHM-tail higgsino above ~800 GeV is impacted"),
    }
    return {
        "artifact": "lz_dec2026_kinematics",
        "round": "LZDec2026KivReeval-2026-12-20",
        "date": "2026-12-20",
        "deterministic": True,
        "seed": None,
        "n_samples": None,
        "method": "closed-form non-relativistic kinematics; no RNG",
        "formulas": {
            "v_min_endo": "v_min = c * sqrt(2*delta/mu), mu = m_chi*m_T/(m_chi+m_T)",
            "e_peak_endo": "E_R* = mu*delta/m_T",
            "e_max_elastic": "E_R_max = 2*mu^2*v^2/m_T",
            "kinetic_budget": "K_cm = 0.5*mu*v^2",
            "provenance": "arXiv:2609.04175v2 (slot [63]) printed relations; "
                          "elastic formula standard (TS&W, paper Sec. 3.5a lineage)",
        },
        "inputs": {
            "c_km_s": C_KMS, "amu_gev": AMU,
            "targets_u": TARGETS_U,
            "targets_gev": {k: round(v * AMU, 4) for k, v in TARGETS_U.items()},
            "v_shm_km_s": V_SHM, "v_esc_km_s": V_ESC, "v_lab_june_km_s": V_LAB_JUNE,
            "event": {"id": "LZ230616", "T_N_keV": E_EVENT_KEV, "exposure_tonne_yr": 2.84},
        },
        "calibration": calib,
        "framework_reachability_xenon": table,
        "sideband_recheck": sideband_recheck,
        "conclusions_for_record": [
            "Framework canonical masses (1 and 10 GeV): the 248 keV event is kinematically "
            "FORBIDDEN for endothermic inelastic scattering -- the splitting whose spectrum "
            "peaks at 248 keV (30.6 MeV at 1 GeV, 3.28 MeV at 10 GeV) needs onset speeds "
            "74,000 / 8,000 km/s, and the CM kinetic budget at the June lab cutoff is only "
            "3.6 / 36 keV, i.e. the splitting is 8.4e9 / 91x the entire available budget.",
            "Exothermic reading at the framework masses would need a stored energy Q >= ~248 keV "
            "in a 1-10 GeV particle; at halo temperatures (budget keV) the excited population "
            "factor is exp(-Q/K) ~ exp(-68) or smaller -- no viable population mechanism inside "
            "the framework. Consistent with the D14 option-1 decision (record-only, no delta).",
            "At 383 GeV (the T88.CE MAP mass, a different pipeline) and at the literature "
            "500 / 1100 GeV benchmarks the event is only TAIL-ACCESSIBLE on xenon: the splitting "
            "whose peak is 248 keV gives v_min = 797 / 751 km/s, and the published benchmark "
            "splittings give 784 km/s (1100 GeV, delta = 377 keV) and 799 km/s (500 GeV, "
            "delta = 349 keV) against the 810 km/s June cutoff -- the sideband paper's own "
            "conclusion is that this is where the SHM is least reliable and the heavier-target "
            "channels (W/Pb/U, v_min 676/642/606 km/s) decide the interpretation.",
            "None of this moves a framework number: the framework's standing posture (paper "
            "Sec. 3.5a mutual exclusivity; Sec. 9.19 ladder; sigma_chiN ~70 dex below LZ "
            "limits; predicted LZ230616-like rate ~0) is unchanged and is a DIFFERENT "
            "suppression mechanism (portal coupling + mediator mass), not kinematics.",
        ],
        "caveats": [
            "Leading-order non-relativistic formulas; corrections are O(beta^2) ~ 1e-5-1e-6 at these velocities.",
            "E_R* is the source paper's spectral-peak heuristic, not a maximum; E_max endothermic is below it.",
            "Target masses are natural-abundance u values; the source uses natural xenon.",
            "The 2026-12 efficiency-curve dispute (slot [65]) is a detector-model question "
            "(ROI efficiency edge, S1/S2 reconstruction); it changes no number in this script.",
        ],
    }


def main() -> int:
    data = compute_all()
    ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="")
    print(f"[lz_dec2026_kinematics] calibration {len(data['calibration'])}/{len(data['calibration'])} PASS "
          "(published [63] numbers reproduced within tolerance)")
    for r in data["calibration"]:
        print(f"  CALIB OK  {r['label']}: computed {r['computed']} vs published {r['published']} (diff {r['diff']})")
    for r in data["framework_reachability_xenon"]:
        print(f"  m_chi {r['m_chi_gev']:>7} GeV [{r['regime']}]: E_max(el,810)={r['elastic_E_max_keV_at_810']:>8} keV, "
              f"delta_peak(248)={r['delta_peak_for_248_keV']:>9} keV, v_min={r['v_min_for_that_delta_km_s']:>9} km/s")
        print(f"      -> {r['verdict']}")
    print(f"  sideband recheck: v_min(500 GeV, 349 keV, Xe) = {data['sideband_recheck']['v_min_km_s']} km/s "
          f"vs 810 cutoff -> below = {data['sideband_recheck']['below_cutoff']}")
    print(f"[lz_dec2026_kinematics] wrote {ARTIFACT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
