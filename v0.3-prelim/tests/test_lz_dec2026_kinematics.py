"""Tests for scripts/lz_dec2026_kinematics.py -- round LZDec2026KivReeval-2026-12-20.

Pins the published numbers of arXiv:2609.04175v2 (paper slot [63]) that the
kinematics script reproduces, the framework-regime verdicts (m_chi = 1 / 10 GeV
kinematically forbidden), and the artifact's determinism (rule 32).
Stdlib only; import-safe (compute_all() has no side effects).
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "lz_dec2026_kinematics.py"
ARTIFACT = REPO / "v0.3-prelim" / "data" / "results" / "lz_dec2026_kinematics.json"


def _load():
    spec = importlib.util.spec_from_file_location("lz_dec2026_kinematics", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


KIN = _load()


def test_calibration_passes_and_is_exhaustive():
    rows = KIN.run_calibration()
    assert len(rows) == len(KIN.CALIBRATION) == 7
    assert all(r["ok"] for r in rows)


def test_vmin_xenon_reproduces_published_784():
    got = KIN.v_min_endo_km_s(1100.0, KIN.TARGETS_U["xenon"] * KIN.AMU, 377.0)
    assert abs(got - 784.0) <= 2.0  # [63] Sec. 1: v_min ~= 784 km/s


def test_vmin_heavy_targets_reproduce_published_676_642_606():
    for elem, want in (("tungsten", 676.0), ("lead", 642.0), ("uranium", 606.0)):
        got = KIN.v_min_endo_km_s(1100.0, KIN.TARGETS_U[elem] * KIN.AMU, 377.0)
        assert abs(got - want) <= 2.0, (elem, got, want)


def test_epeak_reproduces_published_339_and_281():
    assert abs(KIN.e_peak_kev(1100.0, KIN.TARGETS_U["xenon"] * KIN.AMU, 377.0) - 339.0) <= 2.0
    assert abs(KIN.e_peak_kev(500.0, KIN.TARGETS_U["xenon"] * KIN.AMU, 349.0) - 281.0) <= 2.0


def test_delta_for_peak_248_at_500gev_reproduces_published_309():
    got = KIN.delta_peak_kev(500.0, KIN.TARGETS_U["xenon"] * KIN.AMU, 248.0)
    assert abs(got - 309.0) <= 2.0  # [63] Sec. 5: "the event energy alone would prefer ... 309 keV"


def test_framework_regime_is_kinematically_forbidden():
    table = {r["m_chi_gev"]: r for r in KIN.framework_table()}
    for m in (1.0, 10.0):
        r = table[m]
        assert r["v_min_for_that_delta_km_s"] > 5.0 * KIN.V_LAB_JUNE, (m, r)
        assert r["delta_over_budget"] > 80.0, (m, r)
        assert r["verdict"].startswith("FORBIDDEN"), (m, r["verdict"])


def test_physics_consistency_monotonicity_and_saturation():
    m_xe = KIN.TARGETS_U["xenon"] * KIN.AMU
    # v_min decreases with target mass ([63]: "v_min falls as the nuclear mass grows")
    vs = [KIN.v_min_endo_km_s(1100.0, KIN.TARGETS_U[e] * KIN.AMU, 377.0)
          for e in ("xenon", "tungsten", "lead", "uranium")]
    assert vs == sorted(vs, reverse=True)
    # elastic E_max saturates at 2 m_A v^2 as m_chi -> infinity
    sat = 2.0 * m_xe * (810.0 / KIN.C_KMS) ** 2 * 1e6
    big = KIN.e_max_elastic_kev(1e9, m_xe, 810.0)
    assert big < sat and sat - big < 1e-3 * sat
    # kinetic budget always below elastic-scale energies it bounds
    assert KIN.kinetic_budget_kev(1100.0, m_xe, 810.0) < 450.0  # [63]: E_max saturates ~446 keV


def test_artifact_is_deterministic_and_matches_recomputation():
    assert ARTIFACT.exists(), "run scripts/lz_dec2026_kinematics.py first"
    stored = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    fresh = KIN.compute_all()
    assert stored["deterministic"] is True and stored["seed"] is None
    assert stored["framework_reachability_xenon"] == fresh["framework_reachability_xenon"]
    assert stored["calibration"] == fresh["calibration"]


def test_no_rng_no_third_party():
    src = SCRIPT.read_text(encoding="utf-8")
    assert "random" not in src and "numpy" not in src and "scipy" not in src
