"""T32-F regression lock — the McDaniel blank-field null is a PROXY, not a certification.

Added 2026-12-31 with `v0.3-prelim/code/t32_fermi_mcdaniel_proxy_null.py`.

This file LOCKS A NEGATIVE RESULT.  The proxy null was built and run; what it
shows is that the McDaniel 2024 grid cannot be certified by the only blank
fields that exist (they belong to the Circiello 2026 analysis), and that the
channel's headline mass peak is not stable against which dwarfs are included.
A future round that "fixes" this into a positive claim — a detection, a
certified grid, or a licence to lift `FERMI_ALLOW_SIGNAL_PREFERENCE` — must
fail here and go through the breakthrough-label gate instead.

The artifact is committed, so these tests read it; they do NOT need the ~62 GB
scratch blank-field cache and they do NOT re-run the sampler.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = (ROOT / "v0.3-prelim" / "data" / "results"
            / "t32_fermi_mcdaniel_proxy_null.json")

pytestmark = pytest.mark.skipif(
    not ARTIFACT.exists(),
    reason=("t32_fermi_mcdaniel_proxy_null.json absent; run "
            "v0.3-prelim/code/t32_fermi_mcdaniel_proxy_null.py"),
)


@pytest.fixture(scope="module")
def doc() -> dict:
    return json.loads(ARTIFACT.read_text(encoding="utf-8"))


class TestArtifactIsHonestAboutBeingAProxy:
    def test_status_declares_proxy_and_withholds_certification(self, doc):
        status = doc["_meta"]["status"].upper()
        assert "PROXY" in status, status
        assert "DOES NOT CERTIFY" in status, status
        assert "FERMI_ALLOW_SIGNAL_PREFERENCE" in status, (
            "the status line must name the flag it does not license")

    def test_seed_and_resamples_are_recorded(self, doc):
        meta = doc["_meta"]
        assert isinstance(meta["seed"], int)
        assert meta["n_resamples"] > 0
        assert "stochastic_note" in meta

    def test_every_result_block_carries_its_seed_and_interval(self, doc):
        for name, block in doc["results"].items():
            assert block["seed"] == doc["_meta"]["seed"], name
            assert block["n_resamples"] == doc["_meta"]["n_resamples"], name
            lo = block["p_blank_corrected_ci_low"]
            hi = block["p_blank_corrected_ci_high"]
            assert 0.0 <= lo <= block["p_blank_corrected"] <= hi <= 1.0, name

    def test_artifact_states_it_is_not_a_sigma_m_constraint(self, doc):
        text = doc["not_a_sigma_m_constraint"].lower()
        assert "annihilation-plane" in text
        assert "circular" in text
        assert "no standing fit" in text or "wired into no standing fit" in text


class TestMachineryIsValidated:
    def test_validation_reproduces_the_accepted_result(self, doc):
        mv = doc["machinery_validation"]
        assert mv["reproduced_within_accepted_interval"] is True, (
            "the proxy's own machinery must reproduce the accepted "
            "independent-pairing p-value inside that run's Clopper-Pearson "
            "interval, or the proxy is not measuring what it claims to")
        lo, hi = mv["accepted_ci"]
        assert lo <= mv["this_run_p"] <= hi

    def test_accepted_reference_names_the_artifact_it_came_from(self, doc):
        assert "t32_fermi_blankfield_independent_pairing" in \
            doc["machinery_validation"]["accepted_reference"]


class TestTheGridsAreNotTheSameAnalysis:
    def test_no_matched_profile_is_identical(self, doc):
        mm = doc["template_mismatch_on_matched"]
        assert mm["n_identical_profiles"] == 0, (
            "if the two deposits ever share identical per-dwarf profiles, the "
            "blank fields become transferable and the PROXY status must be "
            "re-argued from scratch — do not silently keep it")

    def test_mismatch_is_large_enough_to_matter(self, doc):
        mm = doc["template_mismatch_on_matched"]
        # median max|dTS| across matched dwarfs; the aggregate observed TS is
        # ~15, so a per-dwarf mismatch of this size is not a rounding effect.
        assert mm["median_max_abs_dTS"] > 1.0, mm

    def test_match_map_covers_every_circiello_template(self, doc):
        n_circ = doc["n_matched"] + len(doc["unmatched_circiello_templates"])
        assert n_circ == 50, f"expected 50 Circiello templates, got {n_circ}"
        assert doc["n_matched"] == len(doc["match_map"])

    def test_mcdaniel_dwarfs_without_a_null_are_named(self, doc):
        dropped = doc["mcdaniel_dwarfs_without_blank_field_template"]
        assert dropped, "the dwarfs with no blank-field template must be listed"
        assert doc["n_mcdaniel_dwarfs_total"] - doc["n_matched"] == len(dropped)


class TestHeadlinePeakIsNotStable:
    def test_peak_moves_when_the_unmatched_dwarfs_are_dropped(self, doc):
        ps = doc["mcdaniel_peak_stability"]
        a, b = ps["all_dwarfs"], ps["matched_only"]
        assert a["m_chi_GeV"] != b["m_chi_GeV"], (
            "if the aggregate peak survives dropping the dwarfs that have no "
            "blank-field template, the peak-stability finding recorded in "
            "docs/DATA_SOURCES.md is wrong and must be corrected there too")

    def test_peak_stability_note_is_present(self, doc):
        assert "not stable" in doc["mcdaniel_peak_stability"]["note"].lower()


class TestNoPositiveClaimLeakedIn:
    FORBIDDEN = ("detection", "discovery", "confirmed", "certified", "significant signal")

    def test_status_and_notes_do_not_claim_a_detection(self, doc):
        blobs = [doc["_meta"]["status"], doc["not_a_sigma_m_constraint"],
                 doc["mcdaniel_peak_stability"]["note"]]
        for blob in blobs:
            low = blob.lower()
            for word in self.FORBIDDEN:
                assert word not in low, f"{word!r} leaked into: {blob!r}"

    def test_preference_flag_is_still_off(self):
        t32 = pytest.importorskip("t32_fermi_dwarf_channel")
        assert t32.FERMI_ALLOW_SIGNAL_PREFERENCE is False, (
            "the proxy does not license lifting the cap: its null is built from "
            "the Circiello analysis, not the McDaniel grid this channel reads")
