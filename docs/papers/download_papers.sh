#!/bin/bash
# download_papers.sh — Downloads all v19.2-F project papers to docs/papers/
#
# This script is the source of truth for what papers are part of the project.
# After running, the PDFs are in:
#   docs/papers/verified/*.pdf  (full-text verified)
#   docs/papers/to_verify/*.pdf (downloaded, full read pending)
#
# Re-running this script is idempotent (uses curl -O which overwrites).
# Each paper has a corresponding .md summary in the same directory.
#
# Total download: ~62 MB

set -e

# Absolute anchoring (fixed 2026-11-13): the old `cd "$(dirname "$0")/.."` landed in
# `docs/` rather than the repo root, and each block's relative `cd ../..` then nested
# one level deeper, writing PDFs into docs/docs/docs/... See the header note.
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"   # docs/papers -> repo root
cd "$ROOT"

# Verified: full text read and key values confirmed
mkdir -p "$ROOT/docs/papers/verified"
cd "$ROOT/docs/papers/verified"
echo "=== Downloading verified papers ==="
for url_id in "2207.13111" "2305.05067" "2508.20179" "2510.05682" "2605.00093"; do
  if [ -f "${url_id}.pdf" ]; then
    echo "  [skip] ${url_id}.pdf already exists"
  else
    echo "  Downloading ${url_id}..."
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "${url_id}.pdf"
    echo "    $(stat -c%s ${url_id}.pdf 2>/dev/null || stat -f%z ${url_id}.pdf) bytes"
  fi
done

# 2026-11-09 intake (user's "Useful papers.docx"; registry §7.11). These keep KB-style filenames
# because their .md summaries are named that way; astro-ph IDs are flattened with underscores.
mkdir -p "$ROOT/docs/papers/verified"
cd "$ROOT/docs/papers/verified"
echo ""
echo "=== Downloading 2026-11-09 intake papers ==="
for pair in "2411.11945|2411.11945_tran_2026.pdf" "2512.15869|2512.15869_despali_2026.pdf" "2607.08818|2607.08818_sarratoalos_2026.pdf" "2002.02102|2002.02102_yang_2020.pdf" "2403.11403|2403.11403_zhang_2024.pdf" "astro-ph/9611107|9611107_nfw_1997.pdf" "astro-ph/9508025|9508025_nfw_1996.pdf" "astro-ph/9703057|9703057_burkert_1997.pdf" "astro-ph/9504041|9504041_burkert_1995.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done
echo "  NOTE: Burkert 1995 (ApJ 447, DOI 10.1086/309560) has NO arXiv record and cannot be fetched"
echo "        by this script; see registry §7.5."

# 2026-11-16 (finding F39): Ohana+ 2026 was the only PDF a gate GUARD asserts on
# (test_v40_61_n14_docx_response.py::test_ohana_paper_saved_locally) while no tracked fetcher
# could produce it -- docs/papers/*.pdf is gitignored, and a fresh clone therefore failed that
# guard. It is the single verified summary whose **arXiv:** field is a plain numeric id, so it is
# declared here explicitly rather than by filename inference.
echo ""
echo "=== Downloading F39 guard-required papers ==="
cd "$ROOT/docs/papers/verified"
for pair in "2608.04362|2608.04362_ohana_2026_cloud9_cdm_sidm.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

# To-verify: downloaded but full read pending
mkdir -p "$ROOT/docs/papers/to_verify"
cd "$ROOT/docs/papers/to_verify"
echo ""
echo "=== Downloading to-verify papers ==="
# Target names match the KB filenames on disk (the .md summaries use the same names), so
# re-running really does skip; the old bare-id list re-downloaded 6 duplicate PDFs every run.
for pair in "1007.4198|1007.4198_simon_2011_segue1.pdf" "1306.5010|1306.5010.pdf" "1705.02358|1705.02358_tulin_yu_2018.pdf" "1712.02521|1712.02521.pdf" "1808.06634|1808.06634_read_2019_core_nfw.pdf" "2012.06611|2012.06611_andrade_2022.pdf" "2309.03253|2309.03253_benitezllambay_2023.pdf" "2508.20157|2508.20157_anand_2025_cloud9.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    echo "  Downloading ${url_id}..."
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "    $(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes"
  fi
done

# 2026-11-13 LSB core-check intake (registry §7.12). PDFs are gitignored
# (docs/papers/.gitignore:11 `*.pdf`) so they are LOCAL-ONLY and reproduce from this
# script; each .md summary records the sha256 of the exact PDF the audit read.
mkdir -p "$ROOT/docs/papers/verified"
cd "$ROOT/docs/papers/verified"
echo ""
echo "=== Downloading 2026-11-13 LSB intake (verified) ==="
for pair in "astro-ph/0506345|astro-ph_0506345_sanchezsalcedo_2005_ngc5963.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

mkdir -p "$ROOT/docs/papers/to_verify"
cd "$ROOT/docs/papers/to_verify"
echo ""
echo "=== Downloading 2026-11-13 LSB intake (to_verify) ==="
for pair in "2605.05588|2605.05588_kitazawa_2026_lsb_cores.pdf" "2509.24270|2509.24270_wang_2026_dmdg_collisions.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

# --- 2026-12-31 (F54): the SOURCE paper for the five Kitazawa 2026 LSB galaxies ---
# Di Paolo, Salucci & Erkurt 2019, MNRAS 490, 5451 (DOI 10.1093/mnras/stz2700).
# Uncited KB read: it supplies the R_c values Kitazawa takes verbatim, and its
# per-galaxy Burkert central densities rho_0 (Table G1) are what F54 compares against.
# No SIDM content. Downloaded as v2 (28 pp, 7,425,942 bytes,
# sha256 2347cbf1f63d4753a7772f6facfb3b9bf87c61cbce5b8dc591bd1b108eeb4173).
for pair in "1805.07165v2|1805.07165_dipaolo_2019_urc_lsbg_iv.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

# --- 2026-12-31: Totani 2025, the 20 GeV Milky Way HALO excess (WATCH ITEM, not a channel) ---
# Totani, JCAP 2025(11) 080, DOI 10.1088/1475-7516/2025/11/080, arXiv:2507.07209v3.
# NOTE: the "20 GeV" in the title is a PHOTON energy, not a particle mass; the fitted
# m_chi is 0.5-0.8 TeV (bb) or 40-80 GeV (tau). Unrelated to this repo's own
# "20 GeV" heavy scalar Phi_h in T185_two_mediator.py / T189_beam_dump.py.
# Single-author analysis, not reproduced by the Fermi-LAT collaboration; its required
# <sigma v> is 2-5x ABOVE this repo's live McDaniel-derived dwarf ceiling.
# Downloaded as v3 (32 pp, 6,970,948 bytes,
# sha256 c55be871faa35db87c12c27364fd14dc689a4666627910609bdd5496259ef575).
for pair in "2507.07209v3|2507.07209_totani_2025_20gev_halo_excess.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

# --- 2026-11-17 (option-4 intake from kaggle.docx): local DM density reference ---
# Cited-candidate only. Gives a citable band for the uncited rho_sun = 0.4 GeV/cm^3
# assumption in t196_v18_lz_event_rate.py:68 and dampe_cre_forward_model.py:105.
# No SIDM content (self-interacting/SIDM: 0 occurrences in the PDF text).
cd "$ROOT/docs/papers/to_verify"
for pair in "2305.13358|2305.13358_lim_2025_normalizing_flows_gaia_dr3.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done
cd "$ROOT"

# --- 2026-11-21 (option-1 intake from siidm.docx): inelastic two-state SIDM context round ---
# Slots [59]-[62]. Cited context only (paper section 9.19); no parameter adopted.
# Verified via arXiv records; 2604.15006 is a preprint (no journal_ref as of 2026-11-21).
mkdir -p "$ROOT/docs/papers/verified"
cd "$ROOT/docs/papers/verified"
echo ""
echo "=== Downloading 2026-11-21 inelastic-SIDM intake papers ==="
for pair in "1612.06681|1612.06681_blennow_2017.pdf" "2010.08562|2010.08562_chua_2020.pdf" "2210.16328|2210.16328_oneil_2023.pdf" "2604.15006|2604.15006_duan_2026.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

# --- 2026-11-26 (euclid1.docx intake): Euclid DR1-Foundation strong-lensing round ---
# 2611.27249 -> verified/ (full Letter read 2026-11-26, see KB summary).
# ECLIPSE A/C -> to_verify/ (abstract-level only; full read pending).
# See registry section 7.15. Context-only, no paper slot assigned.
mkdir -p "$ROOT/docs/papers/verified" "$ROOT/docs/papers/to_verify"
cd "$ROOT/docs/papers/verified"
echo ""
echo "=== Downloading 2026-11-26 Euclid DR1-Foundation intake (verified/) ==="
for pair in "2611.27249v1|2611.27249_yang_2026_baryon_sidm_lensing.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done
cd "$ROOT/docs/papers/to_verify"
echo ""
echo "=== Downloading 2026-11-26 Euclid DR1-Foundation intake (to_verify/) + Roche 2026 (2611.27249 ref [24]) ==="
for pair in "2611.15883v2|2611.15883_euclid_collaboration_2026_eclipse_a.pdf" "2611.15888v1|2611.15888_euclid_collaboration_2026_eclipse_c.pdf" "2608.30079v1|2608.30079_roche_2026_ggsl_excess.pdf"; do
  url_id="${pair%%|*}"; out="${pair##*|}"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

echo ""
# --- Round LZDec2026KivReeval-2026-12-20 (December 2026 LZ KIV recheck) ---
for spec in "2609.04175 2609.04175_rodd_sideband_2026.pdf" "2612.13677 2612.13677_chattaraj_many_interpretations_2026.pdf" "2612.25030 2612.25030_newstead_dent_efficiency_dispute_2026.pdf" "2609.02608 2609.02608_dimauro_kinematic_edge_2026.pdf" "2609.01590 2609.01590_wu_zhang_zhu_higgsino_fermilat_2026.pdf"; do
  url_id=${spec% *}
  out="$ROOT/docs/papers/verified/${spec#* }"
  if [ -f "$out" ]; then
    echo "  [skip] $out already exists"
  else
    curl -sL "https://arxiv.org/pdf/${url_id}" -o "$out"
    echo "  Downloaded ${url_id} -> $out ($(stat -c%s "$out" 2>/dev/null || stat -f%z "$out") bytes)"
  fi
done

echo "=== Done ==="
ls -la "$ROOT/docs/papers/verified/"*.pdf "$ROOT/docs/papers/to_verify/"*.pdf 2>&1 | wc -l
echo "PDFs in docs/papers/"
