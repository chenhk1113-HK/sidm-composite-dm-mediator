# sidm-composite-dm-mediator

> ⚠️ **Disclaimer:** a personal project built out of curiosity, using Hermes with **MiniMax M3** and **Qwen3.8_Flash_Next** as the coder and **Grok**, **Doubao**, **Qwen 3.8 Max** and other AIs as reviewers.

**Standing:** branch `wip/v19.2-F-init` (also the GitHub default branch) · **version of record `v40.65-EuclidLensCensusRound-FrontPageRefresh-2026-11-28`** · save tags `v19.2-F-RecordSave-2026-11-21` → commit `309cf21` and `v19.2-F-RecordSave-2026-11-15` → commit `c0adf38` · previous saves `v19.2-F-RecordSave-2026-11-11` → `dffbf11` and `v19.2-F-RecordSave-2026-11-10` → `4098d01` · record regeneration `v19.2-F-T88CERegenRound4-2026-11-12` → commit `e73a963` (standing MAP re-derived on the corrected Born transfer factor: log Z **−165.32 ± 0.081**, m_χ **383 GeV**, m_φ **513 MeV**) · LSB core check `v19.2-F-LSBChannelRound5-2026-11-13` → Channel 14 (NGC 5963) shipped as a production constraint at **both** 0.2 and 0.1 cm²/g, ladder σ/m₀ **0.130 → 0.089 / 0.078** (key finding 9) · paper `v0.3-prelim/docs/PAPER_V1_DRAFT.md` · 15-layer release gate **15/15 PASS** (certified 2026-11-28 on `f5c5966`, tree `0fed3e68`, the v40.65 VERSION-bump commit — the tree the round's save tag `v40.65-EuclidLensCensusRound-FrontPageRefresh-2026-11-28` points at; pytest layer **3821 passed / 25 skipped / 40 deselected** in 1459.54 s, drift **120/120 ALL CLEAR**, executed with **no leniency flag set**; raw log [`docs/evidence/gate_run_euclid_lens_census_20261128.txt`](docs/evidence/gate_run_euclid_lens_census_20261128.txt); the badge above is that log's triple. The badge moved 3810 → 3821 for one traceable reason: the 12 selected test items added by the 2026-11-27 canonical-migration guard re-pinning landed after the previous certification commit; the census reconciles on this tree with **residual 0** — 3883 nodeids collected, 3843 selected, 40 deselected, 3 module-level skips, predicting 3846 run items against 3846 measured (3821 passed + 25 skipped) (`v0.3-prelim/data/results/pytest_census_inventory.json`). Previous certification `4849b6f` (tree `c7811b2`, the F49 certification-hash-guard round, 3810 / 24 / 40 in 1290.99 s, drift 120/120, `docs/evidence/gate_run_f49_hash_guard_20261118.txt`) Previous certification `cbcdba1` (tree `f4d4584`, 3789 / 24 / 40 in 1358.85 s, `docs/evidence/gate_run_t215_measurement_20261117.txt`). The badge re-derivation run (`ce7ce4a`, 3781 / 25 / 40 in 1558.05 s) used the census guard's documented `T82_README_DRIFT_LENIENT=1` escape and is filed as [`docs/evidence/gate_run_vendoring_census_transition_20261116.txt`](docs/evidence/gate_run_vendoring_census_transition_20261116.txt); the round's two red runs are filed too — `6b9c603` (3 failures, all defects in new guards) [`docs/evidence/gate_run_vendoring_census_20261116.txt`](docs/evidence/gate_run_vendoring_census_20261116.txt) and `d8f1845` (2 failures, both inside the census guard itself, finding F44) [`docs/evidence/gate_run_vendoring_census_strict_red_20261116.txt`](docs/evidence/gate_run_vendoring_census_strict_red_20261116.txt); previous certification [`docs/evidence/gate_run_f39_bootstrap_20261116.txt`](docs/evidence/gate_run_f39_bootstrap_20261116.txt); the save-tag certification on `c0adf38` is `docs/evidence/gate_run_committed_20261115.txt` — each log certifies only the tree it ran on, and the gate asserts only its enumerated layer claims, not a whole-document verdict). Round-by-round history is in [`CHANGELOG.md`](CHANGELOG.md), [`CURRENT.md`](CURRENT.md), the branch front page [`v0.3-prelim/README.md`](v0.3-prelim/README.md) and [`v0.3-prelim/docs/archive/phases/`](v0.3-prelim/docs/archive/phases/), not on this page.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![WIP Paper](https://img.shields.io/badge/wip_paper-v19.2--F--init-blueviolet)](v0.3-prelim/docs/PAPER_V1_DRAFT.md)
[![Gate](https://img.shields.io/badge/gate-15%2F15_layers_pass-green)](scripts/verify_release_gate.py)
[![Tests](https://img.shields.io/badge/tests-3912_pass%20%7C%2024%20skip%20%7C%2040%20deselect-green)](scripts/verify_release_gate.py)

**Pairing declaration (findings F26/F33; canonical migration 2026-11-27):** this document quotes amplitudes in two pairings. The LIVE canonical pair is f_H = 0.7501856343179664 with σ_0 = 0.004153567626359954 cm²/g and σ_peak = 317.4846029028654 cm²/g (v19.2-E A.2 5-parameter DE fit: σ_1 = 1.2 km/s, v_target = 28.47 km/s, a_slope = 1.198). The ARCHIVED pair is f_H = 0.297 with σ_0 = 0.0265 cm²/g and σ_peak = 2025.57 cm²/g. Both pairs give the same halo-level σ_eff = f_H² × (σ/m) = 178.6735 cm²/g at the 28.47 km/s resonance, so no effective prediction changes under the pairing. Unless a sentence says otherwise, unlabelled amplitudes in this document default to the LIVE canonical pairing. The Phase-44 (v19.2-D) amplitudes σ_0 = 0.052 / σ_peak = 174.0 (archived pairing) and 0.008150396851725193 / 27.272481773080454 (live pairing), with σ_1 = 4.4 km/s and v_target = 29.4 km/s, were canonical until 2026-11-27 and are ARCHIVED as superseded by owner decision (registry §7.20); D-era amplitude quotes still standing in body text below refer to that superseded fit pending the versioned-round rewrite. Sources: scripts/constants.py, v0.3-prelim/data/results/canonical_numbers.json, v0.3-prelim/data/results/fH_pairing_registry.json.

---

## Abstract

A velocity-dependent self-interacting dark matter (SIDM) architecture — a multi-resonance σ/m(v), a two-component dark sector, and gravothermal halo evolution — tested against published observations spanning four orders of magnitude in velocity, from ultra-faint dwarfs (v ≈ 3 km/s) to galaxy clusters (v ≈ 500 km/s). Posteriors come from dynesty nested sampling with published likelihoods (LZ, Fermi-LAT, SPARC, Horigome+ 2025, DAMPE, Zhang+ 2025 large-scale structure, Euclid Q1, ALMA PJ011646), not Gaussian proxies. **Scope note (2026-12-31):** that list describes the project as a whole, not the canonical 8-slot fit. `T205_full_likelihood_published.py` carries **zero** Fermi terms — its eight slots are UFD v=3/5/7/10, dSph v=15, Cloud-9 v=28, SPARC v=100 and Cluster v=500. The Fermi term lives in a different fit, `t41_mediator_mass_joint_fit.py` (lines 375 and 755), where it returns exactly 0.0 at both the MAP and the median, so it is inert at the standing points. See finding F51 and `docs/DATA_SOURCES.md` §7.10.

What the project produces is a **constraint map and a no-go catalogue**, not a unified particle model. At the current best fit — the v19.2-E A.2 5-parameter differential-evolution fit under the published σ_unc convention — it clears **5 PASS / 2 MARGINAL / 1 FAIL** on the 8 published channel slots the likelihood evaluates.

**Those 8 slots are not 8 independent measurements (finding F52, 2026-12-31).** They are drawn from **3 independent published measurements plus 1 internal anchor**: Horigome+ 2025 (one combined dSph+UFD analysis supplying 5 velocity bins) 4 PASS / 1 MARGINAL, Randall+ 2008 (Bullet Cluster) 1 MARGINAL, Lelli+ 2016 (SPARC) 1 FAIL, and Cloud-9 v=28 1 PASS — that last slot is **this project's own model output (finding F21), not a measurement**. Counted by source rather than by slot, **1 of the 3 independent published measurements passes**. The bins were not merged and the fit was not re-run (decision D6); the slot tally above is unchanged and still generated by `scripts/canonical_numbers.py`.

The standing joint fit (T41 v0.8, nlive=2000, seed 20261112, regenerated 2026-11-12 on the corrected Born transfer factor) sits at MAP **σ/m₀ = 0.055 cm²/g** (posterior 16/84 **[0.062, 0.281]**), **m_χ = 383 GeV** [287, 742], **m_φ = 513 MeV** [495, 908], g_χ = 0.886, Bayesian evidence log Z = **−165.32 ± 0.081**, and a velocity-slope tension of **0.74σ** against the Yukawa-predicted slope — under the 1.0 threshold the project set for itself. The MAP sits *below* the 16th percentile for σ/m₀, so the interval, not the MAP, is the quotable summary (see finding 5 and its provenance note).

Two results survive every forward path that was tested (§2.6a, §9.17b). Five UV-completion routes are excluded. The attempt to derive the phenomenological σ/m(v) from a single-Yukawa UV sector **failed**: three independent numerical paths converge on the same negative verdict (v19.2-F Phase 3).

From 2026-11-27 the LIVE canonical pairing is the v19.2-E A.2 fit itself (σ_1 = 1.2 km/s at v_target = 28.47 km/s, a_slope = 1.198; σ_peak = 317.48 cm²/g), with the Phase-44 (v19.2-D) fit archived as superseded (registry section 7.20). The migration is pairing-preserving: the halo-level σ_eff at the resonance (178.67 cm²/g) and all eight channel verdicts are unchanged, and the standing joint fit is untouched. A Euclid ECLIPSE DR1 lens round (2026-11-28, registry sections 7.21-7.23) read both ECLIPSE papers end-to-end, built a census on the 7,980 released strong-lens mass models (magnification definition matched to the paper), and recorded a Channel-24-style subhalo forecast: at canonical amplitude the 28.47 km/s resonance predicts a ~57% deficit of detectable subhalos in the 3×10^9-1.2×10^10 M_sun band around group-mass lenses. Record-only: not a likelihood channel, no ladder change, no VERSION physics change.

**ALMA PJ011646 strong lensing (2026-12-08, registry §7.32–7.37).** Freeing the lens centre in a simplified EPL model moves the Einstein radius from 4.0-4.5″ (1.6-1.8× ring) to **2.62″ (1.05× ring)**, fit quality improves 4×, and the mass slope γ = 1.06 excludes isothermal (γ=2) at 9.5×. Multipoles (m=3,4) are unconstrained in this model. The shallower-than-isothermal slope at v~250 km/s supports the elastic velocity-dependent mediator backbone. Record-only, no likelihood wiring.

---

## Key findings

### 1. Channel coverage at the v19.2-E A.2 best fit — 5 PASS / 2 MARGINAL / 1 FAIL

Canonical tally at `v19_2_E_A2_5param_DE_best_fit`, published σ_unc convention (`v0.3-prelim/data/results/canonical_numbers.json`). The 8 slots are velocity bins drawn from published analyses, not 8 independent measurements.

| Channel | v (km/s) | Published constraint | Verdict |
|---|---|---|---|
| UFD | 3 | < 0.155 (Horigome+ 2025) | MARGINAL |
| UFD | 5 | < 0.093 (Horigome+ 2025) | PASS |
| UFD | 7 | < 0.067 (Horigome+ 2025) | PASS |
| UFD | 10 | < 0.047 (Horigome+ 2025) | PASS |
| dSph | 15 | < 0.032 (Horigome+ 2025) | PASS |
| Cloud-9 (M94 RELHIC) | 28 | > 128 floor (internal anchor, finding F21) | PASS |
| SPARC | 100 | 0.193 (Lelli+ 2016) | FAIL |
| Cluster | 500 | < 2.5×10⁻⁴ (Randall+ 2008) | MARGINAL |

**Grouped by source (finding F52, 2026-12-31).** The same eight slots, counted once per source instead of once per slot:

| Source | Slots it supplies | Verdicts | Kind |
|---|---|---|---|
| Horigome+ 2025 (one combined dSph+UFD analysis, Table II) | UFD v=3, 5, 7, 10 and dSph v=15 | 4 PASS / 1 MARGINAL | external measurement |
| Internal model output (finding F21) | Cloud-9 v=28 | 1 PASS | **not a measurement** |
| Lelli+ 2016 (SPARC) | SPARC v=100 | 1 FAIL | external measurement |
| Randall+ 2008 (Bullet Cluster) | Cluster v=500 | 1 MARGINAL | external measurement |

So the eight slots are **3 independent published measurements plus 1 internal anchor**, and counted by source **1 of the 3 independent published measurements passes**. The five Horigome bins share their systematics and are one independent source; the Cloud-9 slot is this project's own model output, not data. The bins were **not** merged and the fit was **not** re-run — `T205_full_likelihood_published.channel_independence_summary()` records `refit_status: "NOT refitted - merging the bins would change the canonical fit (owner declined)"` (decision D6). Full reading: `docs/DATA_SOURCES.md` §7.11; finding `docs/INTEGRITY_FINDINGS_2026-11-04.md` F52.

### 2. Two first-class structural results

- **§2.6a — Cloud-9 vs dSph tension (v = 28 ↔ 15 km/s).** The ratio σ/m(28)/σ/m(15) that Cloud-9 demands is incompatible with the dSph ceiling at Phase-44 parameters. It is a ratio argument, so it survives multi-resonance ansätze. The framework maps this tension rather than explaining it away.
- **§9.17b — the f_H(r) trade-off.** A centre-peaked heavy-component profile (SIDM2c, e.g. f_H(0.5 r_s) = 0.03) fails Cloud-9 and SPARC at observation radii by factors ~300× and ~1900×. This is the framework's fundamental limit, and it is a parameterisation result, not this project's own N-body.

### 3. Two things deliberately NOT counted as no-gos

- **§9.17a (v = 150 km/s)** is a **tuning statement**, not a structural exclusion: one chosen peak height overshoots Sameie+ 2020 by 1.5×, and a peak in (1.11, 3.33) cm²/g satisfies both constraints.
- **§2.8 (background UV derivation)** is an **open requirement**, not another exclusion.

### 4. Five UV-completion exclusions

Magnetic dipole DM; hidden U(1) with a 10 MeV pseudo-Dirac partner; GeV-scale inelastic DM; the published best-fit p-wave resonance; and the one-mediator UV scaling argument — the least specific of the five, an exclusion at the Phase-44 baseline rather than a theorem. A two-mediator Drobczyk 2025 candidate survives at δ = 0.43% fine-tuning but does not resolve the Cloud-9 vs dSph tension.

### 5. Numbers of record

Historical, superseded (v0.7 MAP, pre-T88.E, nlive=2000, seed 20261112): log Z **−164.87 ± 0.083**, m_χ **311 GeV**, m_φ **697 MeV**, σ/m₀ **0.24 cm²/g**, velocity index a **0.08**, tension **0.86σ**, ε_γ = **1.41 × 10⁻²⁰**, α_X = **4.18 × 10⁻⁸**. The table below is the v0.8 MAP.

| Quantity | Value | Note |
|---|---|---|
| **σ/m₀** (joint fit, galactic scale) | **0.227 cm²/g [0.062, 0.281]** | posterior 16/50/84; MAP 0.055 lies *below* the 16th percentile |
| Bayesian evidence log Z | **−165.323 ± 0.081** | T41 v0.8 headline, nlive=2000, seed 20261112 |
| m_χ | **461 GeV [287, 742]** | 16/50/84; MAP 383 GeV |
| m_φ | **669 MeV [495, 908]** | 16/50/84; MAP 513 MeV |
| g_χ | **1.47 [1.15, 1.81]** | 16/50/84; MAP 0.886 |
| Velocity index a | **+0.153 [+0.087, +0.338]** | Yukawa tension **0.74σ** at the MAP (**0.20**); **0.60–0.85σ** across the whole 16–84 posterior |
| Channels | **22** | catalog count; 8 slots are what the likelihood evaluates |
| Test badge (T89-era, historical) | **677 pass, 8 skip** | live count in the verification section below |

> **Standing-map provenance note (updated 2026-11-12).** `scripts/canonical_numbers.py` builds
> `t41_v08_standing_map` by reading `t41_mediator_mass_joint_fit_t88ce_v08_with_euclid_lensing_and_subhalo_forecast_nlive2000.json`
> (nlive = 2000, `T41_SEED = 20261112`, dynesty `rstate = default_rng(seed)`). That artifact was
> regenerated on 2026-11-12 by `scripts/regenerate_t88ce_chain.py` under the **corrected** 2026-11-11
> t40 Born transfer cross-section, so the pre-correction values it used to carry (a = +0.132, tension
> 0.81σ, m_χ 478 GeV) are gone from the registry. Every number above, including the 68% intervals, is
> read from the artifact: `credible_68pct` is now computed from `quantiles_16_50_84` instead of the
> frozen `T41_V08_CREDIBLE_68PCT` literal, and `reported_sigma` is derived from `a_difference`.
> Seed sensitivity: three pinned seeds at nlive=2000 give `a_difference` 0.54–0.74 and σ/m₀ at MAP
> 0.055 / 0.067 / 0.270, i.e. the MAP is not a stable summary; the posterior interval is.
> "0.74σ" is a normalized gap |a_data − a_Yukawa| against a threshold of 1.0, **not** a posterior
> uncertainty.

Provenance: `v0.3-prelim/data/results/t41_mediator_mass_joint_fit_t88ce_v08_with_euclid_lensing_and_subhalo_forecast_nlive2000.json`, mirrored in `v0.3-prelim/data/results/canonical_numbers.json`. `scripts/t82_audit.py` re-checks these numbers against those artifacts on every run.

### Pre-regeneration historical values (superseded by 2026-11-12 regeneration)

**Pre-regeneration v0.7 (nlive=2000, pre-T88.E):** log Z **−163.29 ± 0.085**, m_χ **770 GeV**, m_φ **453 MeV**, σ/m₀ **0.27 cm²/g**, velocity index a **+0.34**, tension **0.60σ**.

**Pre-regeneration v0.8 (post-T88.E, nlive=2000):** log Z **−164.87 ± 0.084**, m_χ **478 GeV**, m_φ **488 MeV**, σ/m₀ **0.06 cm²/g**, velocity index a **+0.13**, tension **0.81σ**.

These pre-regeneration values were quoted in earlier versions of this document and in `CURRENT.md`, `docs/LAYMAN_SUMMARY.md`, and `CITATION.cff` before the 2026-11-12 Born-factor correction. They are preserved here for audit traceability.

### 6. The direct-detection bottleneck

Astrophysics likes this benchmark; direct detection does not see it. LZ, XENONnT and PandaX null results push the kinetic-mixing parameter to ε ~ **10⁻³⁷** **at the posterior median** — the MAP is far lower (10⁻⁵³), and the 16/84 posterior spans 10⁻⁵³ to 10⁻²¹, so ε is only weakly constrained by the present data (prior is log-uniform over 10⁻⁶⁰ to 10⁻¹). The predicted composite-DM σ_DM-nucleon is ~10⁻¹¹⁷ cm², with a 50–80 order form-factor uncertainty band, i.e. ~71 orders below LZ sensitivity; because that prediction is ε-dependent, it inherits the same MAP-versus-interval caveat. Any future dark-photon SIDM construction has to explain why ε is that small.

### 7. The c–M anchor is reduced, not resolved

Under the Elbert+ 2015 c-tau prescription the framework puts Cloud-9 at c_200 = 6.0 against Ohana+ 2026's measured 4.0: **+0.75σ** against the Diemer+ 2019 relation and **+2.06σ** against Ohana+ 2026's own relation. An earlier "3.2σ → 0.32σ" statement subtracted across two different c–M relations and is withdrawn.

### 8. Mixed statistics, honestly disclosed

Multi-resonance wins the raw joint log-likelihood (+6.08 log-units over constant σ/m) and loses on BIC (+3.22 favouring the simpler model). The earlier Phase 44 headline of +8.10 log-units for the free joint fit is SPARC-dominated under leave-one-out (Phase 47). On rotation curves alone, Burkert wins decisively (log Z −963 vs −3300). The Bayes factor on the joint channels is moderate (log B = 2.41). The σ/m₀ MAP is stable to ±20% under a baryonic-feedback nuisance parameter up to f_fb = 0.75.

### 9. LSB core check — a new production upper bound, and one published timescale that fails its own arithmetic

- **New channel (Channel 14, shipped 2026-11-13).** NGC 5963 is a low-surface-brightness disk galaxy whose dark halo has a *small* core (0.42-0.95 kpc). A halo with strong self-interactions would have gravothermally collapsed and grown a large core billions of years ago. Sánchez-Salcedo, Melnick & Vega 2005 (astro-ph/0506345) give **σ/m₀ ≲ 0.2 cm²/g at 95% CL** (≲ 0.1 on their tightest fit, ≲ 0.08 if the halo must survive more than a Hubble time), quoted at **v₀ = 100 km/s — the same reference velocity this project pins (V_REF = 100 km/s)**, so the bound maps with no rescaling; the collisions themselves happen at v ≈ 150 km/s. It is a one-sided upper bound: σ/m → 0 (CDM) costs nothing.
- **Both arms ship as production** (owner decision 2026-11-13). Same ladder, seeds 20261113 / 20261114: 12-channel log Z −5.749 / −5.802 with σ/m₀ 0.130 / 0.123 [0.03, 1.49] → **+ LSB @ 0.2 cm²/g: −6.059 / −6.004, σ/m₀ 0.089 / 0.088 [0.03, 0.50]**, a 1.53 → **+ LSB @ 0.1 cm²/g: −6.232 / −6.234, σ/m₀ 0.078 / 0.075 [0.02, 0.34]**, a 1.57. Sampler noise is 0.05-0.11 in log Z, so Δ log Z = −0.31 and −0.48 are 3-5x the noise: **mild tension, not a rejection**. The 68% upper bound tightens about 3x.
- **Cautionary audit of a published claim.** Kitazawa 2026 (arXiv:2605.05588, v1 only, no journal reference) concluded from five field LSB galaxies that σ/m ~ 0.1 cm²/g is favoured and 1 cm²/g excluded. Its printed core-formation times are **10^3 smaller than its own equations produce** — 30/30 entries across all six tables (ratios 952-1072). Recomputed, those halos need **σ/m ≳ 10.3–97.6 cm²/g** to form their cores in 11–13 Gyr (24.5–81.7 in the z=2.45 scenario alone; 10.3 is the lowest, in the densest scenario). This project cites the paper as an audit example only, never as evidence for or against a cross section. Its halo catalogue passes an NFW mass check (M(<R_c)/M_dyn = 0.9146–1.0373 over all 15 scenario×halo rows, worst deviation 8.5%), so the defect is the time column, not the halos. **Disclosed (F54):** its R_c column is Di Paolo+ 2019's core radius verbatim, but its ρ_s is not Di Paolo's density — it is a proto-cluster assumption from the paper's eq. (20). The audit is reproducible: the paper's PDF is archived under `docs/papers/to_verify/` (sha256 recorded in the registry), its 30 table rows are transcribed in `channels_lsb_core.KITAZAWA_SCENARIOS` and verified row-by-row against the PDF, and the discrepancy is pinned by tests in `v0.3-prelim/tests/test_lsb_core_channel.py` (`bash docs/papers/download_papers.sh` re-fetches the PDFs — they are gitignored).
- **Why LSB data cannot pin σ/m yet.** For the same halos at σ/m = 1 cm²/g, four published timescale conventions give 0.3, 7, 270-900 and 2,300-13,800 Gyr. The *upper* bound (a halo that did not collapse) is usable; a *lower* bound from core-formation timing is not, until the conventions are reconciled.

### 10. Euclid ECLIPSE lens round — the model is silent at cluster scale and a subhalo deficit is forecast (record-only)

- **Cluster GGSL is a dead end for the canonical amplitude.** Rebuilt on the vendored Yang+ 2024
  forward model with host convergence and 11-view map selection (t41_v08, registry section 7.16a),
  the strong-lensing subhalo boost ratio sits at 0.83-0.86 — at or below the CDM baseline — and a
  boost scan up to 10,000× canonical never reaches the published 1.43-2.65× enhancement. No k* exists.
  Published cluster lensing constrains σ_eff(100-1,500 km/s) where the canonical curve is a 10^-3
  tail; the published enhancement itself is methodology-dependent (the ECLIPSE/GGSL literature debate).
- **LSB/core channel: gate open, model too weak.** The parametric baryonic-suppression gate
  (γ* = 0.099) is open at LSB velocities (γ_sigma 0.19-0.26), but the canonical curve predicts
  NGC 5963 cores of 0.246-0.272 kpc against the observed 0.42-0.95 kpc (t41_v09); dwarf cores need
  4,000-46,000 cm²/g in the parametric core-inversion (t41_v11), thousands of times above every
  project ceiling. Record-only.
- **Real-Euclid census (t41_v12).** All 7,980 success-consensus ECLIPSE-C mass models joined to
  ECLIPSE-D host properties: Einstein radii median 0.848" (16-84% 0.605-1.285) against the paper's
  0.85" (0.61-1.29"); photometry-table magnification median 8.21 (4.2-17.2) against the paper's
  8.1 (4.2-16.8), 105 systems μ>60 against 92 (snapshot vintage, disclosed). All released slopes are
  fixed-isothermal — a free-slope SIDM core test needs re-modelling the paper defers.
- **Subhalo deficit forecast (t41_v13).** Channel-24-style construction on the real census: at
  canonical amplitude, evaluating σ_eff at subhalo **internal** velocities puts the 28.47 km/s
  resonance (178.67 cm²/g) on subhalos of ~3×10^9-1.2×10^10 M_sun — exactly the mass range a
  1%-of-enclosed-mass anomaly search sees — and predicts those subhalos evaporated within tens of
  Myr at group densities. Forecast: ~57% deficit against the CDM census (21% in the orbital-velocity
  reading; 97% at a hypothetical 10× boost). Record-only: Euclid DR1 has no published subhalo
  anomaly census, and the released SIE+shear tables contain no point-mass perturbations.

### 11. ALMA strong lensing on PJ011646 — Einstein radius, mass slope, and lens centre measured at 0.1″ resolution (record-only)

- **The lens centre was the dominant error.** Early simplified runs (fixed centre) gave θ_E = 4.0-4.5″ (1.6-1.8× the observed ring). Freeing the lens centre (Amvrosiadis+ 2026 does this) moved θ_E to **2.62″ (1.05× ring)**, fit improved 4×, and γ = 2 (isothermal) excluded at **9.5×**.
- **Result:** γ = 1.06 [1.06, 1.20], θ_E = 2.62″, centre = (−0.75, −0.67)″ matching the clump light centroid. No parameters pinned. This is the only self-consistent configuration in the simplified model (registry §7.34).
- **Multipoles (m=3,4) failed in this model.** Free amplitudes ran to ceiling (0.1 → 0.5); fixed at published k3=1.54%, k4=1.47% forced centre to boundary, degraded J 1.65×, collapsed γ=2 exclusion to 1.3×. The paper warns its spherical multipole formalism is biased for q≃0.6 (registry §7.35–7.37).
- **Implication for SIDM:** γ ≈ 1.06 (shallower than isothermal) at v~250 km/s reinforces the elastic mediator picture — the cross-section must not fall too fast between dwarf and cluster velocities. Consistent with Cloud-9/RELHIC direction.
- **Record-only:** no likelihood wiring, no VERSION change, no channel verdict changed. Full details in registry §7.32–7.37 and `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_centerfree.json`.

---

## Layman summary

**What was tried.** Dark matter may scatter off itself. The project writes down one concrete recipe for that — a scattering strength that changes with the speed of the colliding particles, with resonance peaks at dwarf-galaxy, disk-galaxy and cluster speeds — and asks whether a single recipe can fit every published measurement at once.

**What happened.** It fits most of them. Out of eight measured velocity bins, five agree, two are borderline, and one — the rotation curves of disk galaxies — clearly disagrees.

**New since November 2026.** A faint disk galaxy (NGC 5963) has a dark halo with a *small* core. If dark matter interacted strongly, that halo would have collapsed into a big core long ago. It didn't, which caps the interaction strength near 0.2 cm²/g. Adding that cap moves the project's favoured value from 0.13 down to 0.09 cm²/g and shrinks its upper limit about three-fold. A published paper that claimed faint galaxies *require* 0.1 cm²/g was audited and found to have a timing column 1000x too small — it is cited here as a warning about how such timings are done, not as evidence. That cap is now part of the standing record (version **v40.64**), and the older 0.68 cm²/g figure some earlier documents quoted has been retired as unreproducible. In the current version (v40.65): the model's resonance was tightened — the narrow 1.2 km/s-wide peak at 28.47 km/s became the live canonical and the 4.4 km/s description was archived (nothing measured changed; both imply the same effective physics) — and a first check against real Euclid strong-lensing data was recorded: in the mass range Euclid can see around heavy galaxies the model predicts roughly half the small dark clumps standard physics expects, a testable shortfall recorded as a forecast only.

**New: ALMA lensing on PJ011646 (December 2026).** A galaxy acts as a gravitational lens, bending a more distant galaxy into a ring. Our simplified model had the lens in the wrong place — the centre was pinned to the image middle, forcing the predicted ring to be twice too big. When we freed the centre, the predicted ring snapped to the observed size (2.62″), the mass slope came out shallower than isothermal (γ ≈ 1.06, with γ=2 excluded 9.5×), and the lens centre matched where the clump light actually peaks. This is a clean, self-consistent result. Multipoles (small wiggles in the mass) couldn't be constrained by our simplified model. The shallower slope at this galaxy's speed (~250 km/s) supports the velocity-dependent mediator picture — the cross-section falls between dwarf and cluster speeds but not as fast as some models predict.

**What was ruled out.** Five ways of building the recipe out of known particles each fail. If this recipe is real, the dark sector is not a simple copy of the Standard Model. Trying to derive the recipe from first principles also failed: three separate calculations all said no.

**What it does NOT do.** It does not prove dark matter self-interacts. It does not offer a working particle model. It does not resolve the S8 or H0 tensions, and it does not rule out ΛCDM. It is a map of what is allowed, what is excluded, and where the model breaks.

**Why that is still worth publishing.** A constraint map with named exclusions and a documented failure tells the next person where to dig. Every number is tied to a public dataset, a seed-pinned sampler run, and a script that re-checks the documents against the code.

---

## Where to read next

| If you want | Read |
|---|---|
| 60-second status | [`CURRENT.md`](CURRENT.md) |
| One-page extract | [`EXTRACT.md`](EXTRACT.md) |
| The paper | [`v0.3-prelim/docs/PAPER_V1_DRAFT.md`](v0.3-prelim/docs/PAPER_V1_DRAFT.md) |
| Assumptions and limits before quoting any number | [`MODEL_ASSUMPTIONS_AND_LIMITATIONS.md`](MODEL_ASSUMPTIONS_AND_LIMITATIONS.md) |
| Known defects and the honesty ledger | [`docs/INTEGRITY_FINDINGS_2026-11-04.md`](docs/INTEGRITY_FINDINGS_2026-11-04.md) |
| Document map | [`docs/INDEX.md`](docs/INDEX.md) |
| Plain-language walkthrough | [`docs/LAYMAN_SUMMARY.md`](docs/LAYMAN_SUMMARY.md) |
| Round-by-round history | [`CHANGELOG.md`](CHANGELOG.md) |

---

## Quick start

```bash
git clone https://github.com/chenhk1113-HK/sidm-composite-dm-mediator.git
cd sidm-composite-dm-mediator

# Required: config.py needs this, otherwise the suite cannot find the project root.
# Use the Windows form: an MSYS path like /c/Users/... is joined naively by three
# test modules and yields C:\c\Users\... -> 3 collection errors.
export DM_SIDM_PROJECT_ROOT="$(cygpath -w "$PWD")"

# The suite is developed and gated on Python 3.12: CI pins 3.12 (self_check.yml) and the
# local working venv used for record rounds (.venv-sidm-bench) is 3.12.13. The previous
# instruction here said 3.11, which no longer matches either.
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Test layer only (exactly what CI installs): pip install -r requirements-ci.txt

# Docs-vs-code drift audit — should print "ALL CLEAR: N/N checks passed"
python scripts/t82_audit.py

# Test suite (no --ignore flags: the gate's ignore list is empty)
pytest v0.3-prelim/tests/ -q

# The 15-layer release gate used for every record commit
python scripts/verify_release_gate.py --quick
```

The headline fit is a stored artifact, not a re-run: read `v0.3-prelim/data/results/t41_mediator_mass_joint_fit_t88ce_v08_with_euclid_lensing_and_subhalo_forecast_nlive2000.json` for log Z and the MAP. That stored run records `wall_seconds` = 751.7 s (~12.5 min). The documented nlive=2000 driver is `scripts/t76_run_nlive2000.py`, which writes T41's fixed output path; the headline file above is the renamed result plus `scripts/t88ce_postprocess.py`.

---

## Repo layout

| Path | What is in it |
|---|---|
| `v0.3-prelim/code/` | the main code — likelihoods, forward models, fits, constants |
| `v0.3-prelim/data/results/` | result JSONs; `canonical_numbers.json` is the single source of truth |
| `v0.3-prelim/tests/` | the pytest suite |
| `v0.3-prelim/docs/` | the paper, per-round reports, referee responses, archive |
| `docs/` | integrity ledger, consolidated reviews, evidence folders, literature KB |
| `scripts/` | `verify_release_gate.py`, `t82_audit.py`, `drift_guard.py`, re-derivation scripts |
| `v0.1-prelim/`, `v0.2-prelim/` | historical earlier fits, kept for provenance |
| `CURRENT.md`, `EXTRACT.md` | standing status, one-page extract |

---

## How this repo is verified

- **15-layer release gate** (`scripts/verify_release_gate.py`) runs on every record commit; its 15 layers are pytest, `audit_units.py`, `drift_guard.py`, `t82_audit.py`, `audit_claims.py`, `check_fabrication.py`, `check_breakthrough_label.py`, `audit_doc_anchors.py`, `audit_model_provenance.py`, `audit_hierarchy_chain.py`, `audit_pdf_render.py`, `triage_pdf_advisory_flags.py`, `audit_stale_strings.py`, `audit_glyph_coverage.py`, `audit_register_state.py`. Current head: **15/15 PASS**, pytest layer **3,912 passed / 24 skipped / 40 deselected** in 1299.24 s (certified 2026-12-31 on `978347c`, tree `99b4376`, raw log `docs/evidence/gate_run_dipaolo_source_20261231.txt` — the F54 Di Paolo source-read round; that log certifies `978347c` itself and this paragraph/badge edit lands in the next commit, so the log certifies the tree immediately before this edit), drift audit **120/120 ALL CLEAR**, executed with **no leniency flag set**. The badge did **not** move: the F54 round adds no test, so the census is unchanged at 3,912 / 24 / 40. Previous certification on `3d2bddc` (tree `23127e7`, 3,912 passed / 24 skipped / 40 deselected in 1224.57 s, log `docs/evidence/gate_run_lsb_three_scenarios_20261231.txt`, the F53 three-scenario extension round — that is the run the badge's 3907 → 3912 move came from: the 5 new `TestSigmaRequirementAllScenarios` tests that lock the F53 σ/m requirement across all three Kitazawa proto-cluster scenarios). Previous certification on `f8195d0` (tree `75911de`, 3,907 passed / 24 skipped / 40 deselected in 1240.18 s, log `docs/evidence/gate_run_channel_count_grouped_20261231.txt`, the grouped-channel-count round, also run with no leniency flag). Before that, `a476ac1` (tree `f2d5355`, 3,907 passed / 24 skipped / 40 deselected in 1268.30 s, log `docs/evidence/gate_run_fermi_proxy_20261231.txt`). That earlier run used `T82_README_DRIFT_LENIENT=1` for one stated reason: the badge still quoted the run before it, so the drift guard's 1% census check failed against a suite that had grown by the 14 new proxy-null regression tests — the flag was used only to let the gate certify the tree so the badge could be re-derived from that log, and the strict re-check on the re-pointed badge passes; the two certifications now cited as current ran with the flag unset. A red run from the same day is kept: `docs/evidence/gate_run_stream_member_L8failure_20261231.txt` — layer 8 (`audit_doc_anchors.py`) caught three DANGLING `registry §7.38` citations that `d53de86` wrote into the paper's bibliography (7.38 is a registry section, not a paper heading); the round's shorter guard battery does not include layer 8, so the defect sat uncaught until a full gate ran, and it was repaired by the repo's existing `registry section N` convention (as in `f5c5966`). The previous certification on `f050565` (3,891 passed / 24 skipped / 40 deselected in 1543.78 s, tree `610f458`, log `docs/evidence/gate_run_stream_member_20261231.txt`), the save-tag certification on `c0adf38` (3,701 passed / 25 skipped / 40 deselected in 1256.83 s), the 2026-11-18 certification on `4849b6f` (3,810 passed / 24 skipped / 40 deselected in 1290.99 s) and the 2026-11-12 certification on `e73a963` (3,665 passed) are kept side by side in `docs/evidence/`; red runs on `a98f1f6` (one CG-16 inventory staleness failure) and `089fd41` (two guard defects: a stale CG-16 inventory and a guard that flagged a docstring, finding F40) are kept too, because showing the failing log is part of the record. Each log certifies only the tree it ran on.
- **Run alongside the gate:** `audit_markdown_tables.py` and `scripts/run_round13_self_check.py` (8 layers) are not gate layers; the self-check runs in the GitHub `Self-check` workflow.
- **Evidence folders** carry the raw logs of each record commit, for example `docs/dual_review_5loop/evidence_CMAnchor_20261110/`.
- **GitHub Actions CI is disabled** (decision D12, 2026-11-08): it had been red since 2026-10-11 and its ignore list certified less than the local gate, whose ignore list is empty. The `Self-check` workflow still runs.
- **Standing disclosures travel with every green run:** the gate asserts its enumerated layers, not the whole document, and skipped or deselected tests prove nothing on their own.

---

## What this repo is NOT claiming

- Not a discovery. The MAP is one point in a prior box that fits multi-channel data, not a measurement.
- Not a Boltzmann-derived relic density. The mapping is a calibrated 1/⟨σv⟩.
- Not a first-principles dark-quark mass. The vector-meson mass is KSFR plus lattice-ratio calibration.
- Not a finished velocity-slope story. The data prefers a ≈ +0.94, the fit lands at +0.132, and the earlier "1.3σ tension" was a sign-flip bug, not physics.
- Not an explanation of the LZ event. The predicted count is 4.8 × 10⁻⁷³ events in 2.84 tonne-years (derivation: `v0.3-prelim/docs/archive/other/T87_LZ_FORWARD_PREDICTION.md`).
- Not an LSB core-formation measurement. The LSB channel (Channel 14) says what σ/m must be **below**, never what it must be above, and it rests on one galaxy whose authors warn their own limit "may be overestimated by as much as a factor 2". A lower bound from core-formation timing is unavailable: four published timing conventions disagree by four orders of magnitude for the same halos.

Full ledger: [`MODEL_ASSUMPTIONS_AND_LIMITATIONS.md`](MODEL_ASSUMPTIONS_AND_LIMITATIONS.md).

---

## Citation

See [`CITATION.cff`](CITATION.cff) for GitHub-native citation metadata and [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md) for the external data sources used and how to cite them in derivative work.

```bibtex
@software{lam_sidm_composite_dm_mediator_2026,
  author = {Lam, K.},
  title = {sidm-composite-dm-mediator},
  version = {v40.64-LSBChannelRound5-FrontPageRefresh-2026-11-15},
  year = {2026},
  url = {https://github.com/chenhk1113-HK/sidm-composite-dm-mediator},
  license = {MIT}
}
```

---

## License

MIT — see [`LICENSE`](LICENSE).
