"""T32 Fermi channel — mass-axis and sigma_v-mapping integrity (added 2026-12-29).

Two defects are pinned here so they cannot come back:

1. MASS AXIS. The McDaniel+ 2024 (arXiv:2311.04982) TS profiles span
   1 <= m_chi/GeV <= 10^4 on 40 log points (Sec. III), but the module declared
   1 GeV - 1 TeV. That mislabelled every mass by 10^(1/39) per row and clamped
   every query above 1 TeV.
   Independent verification of the corrected axis: summing the Circiello+ 2026
   (arXiv:2605.25586v2) per-source profiles over that paper's own nested dSph
   samples reproduces its published peak masses (112.5 / 142.5 / 180.5 GeV)
   only on the 4-decade axis.

2. SIDM -> <sigma v> MAPPING. The old code used a bare alpha = 1e-3, which put
   the mapped cross-section 5-19 decades above the profile ceiling, so every
   evaluation was silently clamped and the channel carried no sigma/m
   information. The mapping is now declared with units, calibrated to a stated
   anchor, and out-of-band cases return 0.0 (no constraint) instead of a
   clamped profile value.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest

t32 = pytest.importorskip("t32_fermi_dwarf_channel")
rl = pytest.importorskip("t32_real_likelihood")

DATA_ROOT = Path(__file__).resolve().parents[1] / "data" / "external" / "fermi_mcdaniel2024"
REFIT_JSON = (Path(__file__).resolve().parents[1] / "data" / "results"
              / "t32_circiello2026_refit.json")
needs_data = pytest.mark.skipif(not DATA_ROOT.exists(),
                                reason="fermi_mcdaniel2024 inputs absent; run scripts/bootstrap_gate_inputs.py --fetch")


class TestMassAxis:
    def test_axis_is_four_decades(self):
        g = rl.get_mass_grid_GeV()
        assert len(g) == 40
        assert g[0] == pytest.approx(1.0, rel=1e-9)
        assert g[-1] == pytest.approx(1.0e4, rel=1e-6), "deposit declares 1 GeV - 10 TeV, not 1 TeV"
        assert math.log10(g[-1] / g[0]) == pytest.approx(4.0, rel=1e-6)

    def test_sigma_v_axis_matches_deposit(self):
        s = rl.get_sigma_v_grid()
        assert len(s) == 60
        assert s[0] == pytest.approx(1e-28, rel=1e-9)
        assert s[-1] == pytest.approx(1e-22, rel=1e-9)

    def test_module_grid_matches_the_saved_arrays_shape(self):
        combined = rl.get_combined_TS_profile(channel="bb", use_J_prior=True)
        assert combined.shape == (len(rl.get_mass_grid_GeV()), len(rl.SIGMA_V_GRID))

    def test_row_21_is_1425_not_4125(self):
        # The historical anchor row (col 21 = 1.366e-26 cm^3/s) was published as
        # "m_chi = 41.25 GeV"; on the declared axis that row is 142.5 GeV.
        assert rl.get_mass_grid_GeV()[21] == pytest.approx(142.51, rel=1e-3)
        assert rl.SIGMA_V_GRID[21] == pytest.approx(1.366e-26, rel=1e-2)

    def test_queries_above_1TeV_are_no_longer_clamped_to_the_top_row(self):
        # 2 TeV and 5 TeV now land on different rows instead of both hitting 1 TeV.
        g = rl.get_mass_grid_GeV()
        i2 = int(abs(g - 2000.0).argmin())
        i5 = int(abs(g - 5000.0).argmin())
        assert i2 != i5 and g[i2] > 1000.0 and g[i5] > g[i2]


class TestSidmToSigmaVMapping:
    def test_alpha_is_declared_with_a_value(self):
        assert t32.FERMI_ALPHA_CM3_PER_S == pytest.approx(
            t32.FERMI_SIGMA_V_ANCHOR_CM3_S / t32.FERMI_SIGMA_M_ANCHOR_CM2_G ** 2, rel=1e-12)
        assert t32.FERMI_ALPHA_CM3_PER_S < 1e-6, (
            "the legacy bare 1e-3 put every mapped point above the profile ceiling")

    def test_anchor_pair_maps_into_the_analysed_band(self):
        sv = t32.FERMI_SIGMA_V_ANCHOR_CM3_S
        lo, hi = t32.FERMI_SIGMA_V_BAND_CM3_S
        assert lo <= sv <= hi
        # At v = V_REF the effective cross-section equals sigma_m_0.
        mapped = t32.sigma_v_from_sidm_cm3_s(t32.FERMI_SIGMA_M_ANCHOR_CM2_G, 0.0,
                                             v_kms=t32.FERMI_MAP_V_KMS)
        assert mapped == pytest.approx(sv, rel=1e-6)

    def test_out_of_band_low_is_reported_as_no_constraint(self):
        # sigma/m = 1e-3 cm^2/g maps to 1.4e-30 cm^3/s, below the survey floor.
        assert t32.sigma_v_from_sidm_cm3_s(1e-3, 0.0) < t32.FERMI_SIGMA_V_BAND_CM3_S[0]
        before = t32.get_fermi_map_status()["below_band"]
        ll = t32.loglike_fermi_sidm((-3.0, 0.5), m_chi_GeV=50.0)
        assert ll == 0.0, "below 1e-28 cm^3/s the survey is insensitive: must be exactly 0"
        assert t32.get_fermi_map_status()["below_band"] == before + 1

    def test_prior_low_edge_is_inside_the_analysed_band(self):
        # With the declared alpha the prior's own low edge is now resolvable,
        # which the legacy bare 1e-3 never reached.
        sv = t32.sigma_v_from_sidm_cm3_s(1e-2, 0.0)
        assert sv >= t32.FERMI_SIGMA_V_BAND_CM3_S[0]

    def test_prior_high_edge_is_treated_as_exclusion_not_silently_clamped(self):
        before = t32.get_fermi_map_status()["above_band"]
        ll = t32.loglike_fermi_sidm((1.0, 0.5), m_chi_GeV=50.0)
        assert t32.get_fermi_map_status()["above_band"] == before + 1
        assert ll < 0.0, "sigma/m = 10 cm^2/g maps past the analysed ceiling -> must disfavor it"

    def test_channel_now_varies_with_sigma_m(self):
        # The defect made the channel sigma_m-independent. With the declared
        # alpha it must separate the low end (invisible) from the high end
        # (excluded).
        low = t32.loglike_fermi_sidm((-2.0, 0.0), m_chi_GeV=50.0)
        mid = t32.loglike_fermi_sidm((-1.0, 0.0), m_chi_GeV=50.0)
        high = t32.loglike_fermi_sidm((1.0, 0.0), m_chi_GeV=50.0)
        assert low == 0.0 and mid == 0.0
        assert high < -1.0

    def test_signal_preference_is_capped_by_default(self):
        # A marginal, look-elsewhere-uncorrected excess must not reward the prior.
        assert t32.FERMI_ALLOW_SIGNAL_PREFERENCE is False
        before = t32.get_fermi_map_status()["preference_capped"]
        vals = [t32.loglike_fermi_sidm((lsm, 0.0), m_chi_GeV=50.0)
                for lsm in (-2.0, -1.5, -1.0, -0.5)]
        assert all(v <= 0.0 for v in vals), vals
        assert t32.get_fermi_map_status()["preference_capped"] > before

    def test_signal_preference_switch_is_honoured(self):
        original = t32.FERMI_ALLOW_SIGNAL_PREFERENCE
        try:
            t32.FERMI_ALLOW_SIGNAL_PREFERENCE = True
            # At the declared anchor the profile prefers the signal (TS ~ 13.8).
            assert t32.loglike_fermi_sidm((-1.0, 0.0), m_chi_GeV=50.0) > 0.0
        finally:
            t32.FERMI_ALLOW_SIGNAL_PREFERENCE = original

    def test_map_status_counters_are_exposed(self):
        st = t32.get_fermi_map_status()
        for key in ("inside_band", "below_band", "above_band", "last_sigma_v_cm3_s"):
            assert key in st


class TestBridgeAudit:
    def test_unit_conversion_constant(self):
        g_per_gev = 1.782661921e-24
        cm2_per_gev2 = 0.3894e-27
        assert (g_per_gev / cm2_per_gev2) == pytest.approx(4579.0, rel=1e-3)

    def test_single_coupling_reading_is_far_out_of_reach(self):
        d = t32.fermi_bridge_check(1.0, 50.0, 50.0)
        assert d["single_coupling_sigma_v_cm3_s"] > 1e-22
        assert d["inside_fermi_band"] is False
        assert d["perturbative"] is False, "sigma/m = 1 cm^2/g needs a non-perturbative coupling"

    def test_bridge_is_independent_of_mediator_mass_in_the_contact_limit(self):
        a = t32.fermi_bridge_check(0.1, 50.0, 100.0)["single_coupling_sigma_v_cm3_s"]
        b = t32.fermi_bridge_check(0.1, 50.0, 400.0)["single_coupling_sigma_v_cm3_s"]
        assert a == pytest.approx(b, rel=1e-9)


@needs_data
class TestCircielloAxisCrossCheck:
    def test_paper_peaks_reproduced_on_the_declared_axis(self):
        import json
        if not REFIT_JSON.exists():
            pytest.skip("refit artifact absent; run v0.3-prelim/code/t32_circiello2026_refit.py")
        doc = json.loads(REFIT_JSON.read_text(encoding="utf-8"))
        paper_peaks = {"Measured": 112.5, "Benchmark": 142.5, "Inclusive": 180.5}
        grid = rl.get_mass_grid_GeV()
        step = grid[1] / grid[0]
        for sample, paper_mass in paper_peaks.items():
            got = doc["circiello"]["bb"][sample]["m_chi_GeV"]
            assert got == pytest.approx(paper_mass, rel=step), (
                f"{sample}: got {got:.2f} GeV, paper {paper_mass} GeV — mass axis is wrong")
