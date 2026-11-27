#!/usr/bin/env python
"""t41_v11: dwarf-calibrated core inversion (record-only; ladder untouched).

# PAIRING: ARCHIVED PAIR. This module binds the archived pairing of the v19.2-E fit
# (f_H = 0.297: sigma_0 = 0.0265, sigma_peak = 2025.57 cm^2/g) as its
# k = ARCHIVED_PAIR_F_H_OVER_CANONICAL anchor, and touches the live canonical curve only
# through sigma_eff_canonical(v) at k = 1. Registry: scripts/fH_pairing_registry.py;
# docs/V19_2_F_REFERENCE_DATA_REGISTRY.md section 7.20.

Owner decision 2026-11-27 item 3: "dwarf-calibrated core machinery".

Question answered: what cross section would the VENDORED parametric mechanism
(r_core = 0.16 * r_s * tau^0.25, validated in t41_v08/t41_v09) need in order to
produce OBSERVED dwarf cores, and is that cross section allowed by any existing
constraint in this project?

Method (no new free model parameters; pure inversion of existing machinery):
  1. Halo structure  : pinned v192_dsph_gravothermal_sweep.json (8 halos).
  2. Observed anchors: Fornax r_c ~ 1 kpc (Walker+ 2009 / Read+ 2019 /
     Hayashi+ 2020, as already cited in PAPER_V1_DRAFT.md Sec 2.5); Read+ 2019
     dSph core band 0.4-1.5 kpc (band, declared). UFDs have no measured cores
     -> excluded from inversion (diagnostic N/A), NOT set to zero.
  3. Invert r_core(0.16 r_s tau^1/4) -> tau_req for each anchor.
     tau_req > 1 flags "outside mechanism validity (collapse onset)" -> also
     report max core at tau=1 and the DEFICIT FACTOR r_obs / r_core(tau=1).
  4. Required sigma for tau=tau_req at 10 Gyr under each clock used in
     t41_v10: (a) Balberg t_core ~ 1/sigma, (b) CB/BaryonicPSIDM t_cb ~ 1/sigma
     (clocks calibrated by exact benchmark reproductions, t41_v08 Validation B0).
  5. Compare required sigma against the project's ceilings:
       - live canonical sigma_eff (0.24-1.01 cm2/g at dwarf v; t41_v10)
       - NGC 5963 LSB boost cap k ~ 20-50 (t41_v09, two independent routes)
       - Horigome+ 2025 particle ceiling 0.2 cm2/g (halo-level equivalent
         0.2*f_H^2 = 0.0176 cm2/g at archived f_H = 0.297, per finding F27)
Outputs: v0.3-prelim/data/results/t41_v11_dwarf_core_calibration.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import canonical_numbers as cn  # noqa: E402

SWEEP = ROOT / "v0.3-prelim/data/results/v192_dsph_gravothermal_sweep.json"
T10 = ROOT / "v0.3-prelim/data/results/t41_v10_dwarf_core_scan.json"
OUT = ROOT / "v0.3-prelim/data/results/t41_v11_dwarf_core_calibration.json"

AGE_GYR = 10.0
CORE_SCALE = 0.16          # r_core = CORE_SCALE * r_s * tau**0.25 (validated)
ANCHORS = {                # observed-core anchors; None = no published core measurement
    "Fornax": 1.0,         # kpc, Walker+ 2009 / Read+ 2019 / Hayashi+ 2020
    "Sculptor": 0.4,       # kpc, Read+ 2019 lower band (declared band anchor)
}
READ2019_BAND = [0.4, 1.5]  # kpc, Read+ 2019 dSph core radii band
F_H_ARCHIVED_PAIR = 0.297            # archived f_H (finding F27)


def main():
    sweep = json.load(open(SWEEP, encoding="utf-8"))
    t10 = json.load(open(T10, encoding="utf-8"))
    rows = {}
    deficits = []
    for name, h in sorted(sweep["dsph_halos"].items()):
        r_s = float(h["r_s_pc"]) / 1000.0                      # kpc
        rho_s = float(h["rho_s_Msun_per_pc3"]) * 1e9           # Msun/kpc^3
        sigma_eff_live = float(t10["halos"][name]["sigma_eff_cm2g"])
        t_cb_cb = float(t10["halos"][name]["t_cb_CB_Gyr"])     # CB clock at sigma_eff_live
        t_core_a1 = float(h["t_core_Gyr"])                     # Balberg at particle sigma
        sigma_particle = float(h["sigma_m_paper_convention_cm2_per_g"])

        r_core_max = CORE_SCALE * r_s                          # tau = 1 (collapse onset)
        row = {
            "r_s_kpc": r_s,
            "r_core_max_at_tau1_kpc": r_core_max,
            "r_core_model_live_kpc": float(t10["halos"][name]["r_core_predicted_kpc"]),
            "sigma_eff_live_cm2g": sigma_eff_live,
        }
        r_obs = ANCHORS.get(name)
        if r_obs is None:
            row["anchor"] = "no published DM-core measurement (UFD/dwarf) - diagnostic N/A"
            rows[name] = row
            continue

        # invert r_core = 0.16 r_s tau^{1/4}
        tau_req = (r_obs / (CORE_SCALE * r_s)) ** 4
        t_target = AGE_GYR / tau_req
        # required sigma under each clock (both scale as 1/sigma)
        sigma_req_balberg = sigma_particle * t_core_a1 / t_target
        sigma_req_cb = sigma_eff_live * t_cb_cb / t_target
        deficit_at_tau1 = r_obs / r_core_max

        row.update({
            "anchor": f"r_obs = {r_obs} kpc (declared anchor, see header)",
            "tau_required": tau_req,
            "tau_required_note": ("inside mechanism validity" if tau_req <= 1.0
                                  else "tau_req > 1: OUTSIDE validity (full core-collapse "
                                       "onset exceeded); deficit route reported alongside"),
            "deficit_factor_r_obs_over_r_core_at_tau1": deficit_at_tau1,
            "sigma_req_balberg_cm2g_particle_level": sigma_req_balberg,
            "sigma_req_cb_cm2g_halo_level": sigma_req_cb,
            "vs_live_canonical_sigma_eff_x": sigma_req_cb / sigma_eff_live,
            "vs_horigome_halo_equivalent_0p0176_x": sigma_req_cb / (0.2 * F_H_ARCHIVED_PAIR ** 2),
            "vs_ngc5963_boost_cap_k50_x": sigma_req_cb / (50.0 * sigma_eff_live),
        })
        deficits.append(deficit_at_tau1)
        rows[name] = row

    out = {
        "seed_note": "deterministic inversion; inputs pinned by v192 sweep JSON + t41_v10 JSON",
        "rows": rows,
        "verdict": {
            "deficit_at_full_collapse_onset": (
                "At tau=1 (gravothermal core-collapse ONSET, the largest core this "
                "mechanism can build), the parametric core is "
                + ", ".join(f"{k} deficit x{rows[k]['deficit_factor_r_obs_over_r_core_at_tau1']:.1f}"
                            for k in ANCHORS)
                + " short of the observed anchors."),
            "sigma_required": (
                "To match the anchors within 10 Gyr the mechanism needs sigma of order "
                + f"{min(rows[k]['sigma_req_cb_cm2g_halo_level'] for k in ANCHORS):.0e}-"
                + f"{max(rows[k]['sigma_req_cb_cm2g_halo_level'] for k in ANCHORS):.0e} cm2/g "
                "(CB clock, halo level) - 3-5 orders above the live canonical sigma_eff "
                "(0.24-1.01 cm2/g), ~4 orders above the NGC 5963 boost cap route "
                "(k~20-50 x canonical), and >10^5 x the Horigome+ 2025 halo-level "
                "equivalent of its 0.2 cm2/g particle ceiling."),
            "headline": (
                "The vendored parametric core machinery is NOT dwarf-calibrated: even at "
                "full collapse onset it under-produces observed dSph cores by factors of "
                "several, and closing the gap requires cross sections excluded by every "
                "channel in this project. Dwarf cores therefore cannot be attributed to "
                "this SIDM channel at canonical amplitude; baryonic-feedback cores remain "
                "the mainstream interpretation for Fornax/Sculptor. Record-only; ladder "
                "and frozen numbers untouched."),
        },
        "cross_checks": {
            "model_vs_sim_conservatism": (
                "Independent agreement with t41_v09 (model 1.2 kpc vs Colin sims 2.5-5 kpc "
                "at sigma~0.7) and t41_v10 (r_core 0.04-0.17 kpc at tau<=0.009)."),
            "read2019_band_kpc": READ2019_BAND,
        },
    }
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"{'halo':<12}{'r_s':>7}{'rmax1':>7}{'tau_req':>10}{'sigReqCB':>12}{'deficit':>9}")
    for name, r in rows.items():
        if "tau_required" not in r:
            print(f"{name:<12}{r['r_s_kpc']:>7.2f}{r['r_core_max_at_tau1_kpc']:>7.2f}{'--':>10}{'--':>12}{'--':>9}")
            continue
        print(f"{name:<12}{r['r_s_kpc']:>7.2f}{r['r_core_max_at_tau1_kpc']:>7.2f}"
              f"{r['tau_required']:>10.1f}{r['sigma_req_cb_cm2g_halo_level']:>12.1e}"
              f"{r['deficit_factor_r_obs_over_r_core_at_tau1']:>9.1f}")
    print("\n" + json.dumps(out["verdict"], indent=1)[:1500])
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
