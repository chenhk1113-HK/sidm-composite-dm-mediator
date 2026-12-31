# EXTRACT — sidm-composite-dm-mediator

**Snapshot: physics record as audited 2026-09-06 (v0.4-prelim + T89) · project state refreshed 2026-11-28 (v40.65) · ~2,550 words**

**Pairing declaration (findings F26/F33; canonical migration 2026-11-27):** this document quotes amplitudes in two pairings. The LIVE canonical pair is f_H = 0.7501856343179664 with σ_0 = 0.004153567626359954 cm²/g and σ_peak = 317.4846029028654 cm²/g (v19.2-E A.2 5-parameter DE fit: σ_1 = 1.2 km/s, v_target = 28.47 km/s, a_slope = 1.198). The ARCHIVED pair is f_H = 0.297 with σ_0 = 0.0265 cm²/g and σ_peak = 2025.57 cm²/g. Both pairs give the same halo-level σ_eff = f_H² × (σ/m) = 178.6735 cm²/g at the 28.47 km/s resonance, so no effective prediction changes under the pairing. Unless a sentence says otherwise, unlabelled amplitudes in this document default to the LIVE canonical pairing. The Phase-44 (v19.2-D) amplitudes σ_0 = 0.052 / σ_peak = 174.0 (archived pairing) and 0.008150396851725193 / 27.272481773080454 (live pairing), with σ_1 = 4.4 km/s and v_target = 29.4 km/s, were canonical until 2026-11-27 and are ARCHIVED as superseded by owner decision (registry §7.20); D-era amplitude quotes still standing in body text below refer to that superseded fit pending the versioned-round rewrite. Sources: scripts/constants.py, v0.3-prelim/data/results/canonical_numbers.json, v0.3-prelim/data/results/fH_pairing_registry.json.

## Project state — 2026-11-28

**Active branch:** `wip/v19.2-F-init`, pushed to `origin` 2026-11-28 (version of record
`v40.65-EuclidLensCensusRound-FrontPageRefresh-2026-11-28`; save tags `v19.2-F-RecordSave-2026-11-21` → `309cf21` and `v19.2-F-RecordSave-2026-11-15` → `c0adf38`,
previously `-2026-11-11` → `dffbf11`, `-2026-11-10` → `4098d01`, numeric `v19.2-F-RecordSave-v1.18`).
**Verification:** 15-layer gate, **15/15 PASS** — on `f5c5966` (tree `0fed3e68`, the v40.65 bump commit, save-tag tree) pytest 3821 passed / 25 skipped / 40 deselected in 1459.54 s, drift 120/120 ALL CLEAR, no leniency flag set (`docs/evidence/gate_run_euclid_lens_census_20261128.txt`); previous — on `4849b6f` (tree `c7811b2`, the F49 certification-hash-guard round) 3810 passed / 24 skipped / 40 deselected in 1290.99 s, drift 120/120 ALL CLEAR, no leniency flag set (`docs/evidence/gate_run_f49_hash_guard_20261118.txt`); previous certification on `cbcdba1` (tree `f4d4584`, T215 wall-time measurement round) 3789 / 24 / 40 in 1358.85 s (`docs/evidence/gate_run_t215_measurement_20261117.txt`); earlier certification on `d9dd729` (tree `ac8b6be`, data-vendoring and census round) 3787 / 24 / 40 in 1304.03 s (`docs/evidence/gate_run_vendoring_census_final_20261116.txt`); the badge re-derivation run (`ce7ce4a`, 3781 / 25 / 40 in 1558.05 s, `T82_README_DRIFT_LENIENT=1` recorded) is `docs/evidence/gate_run_vendoring_census_transition_20261116.txt`, and the round's two red runs (`6b9c603`, 3 guard defects; `d8f1845`, 2 failures inside the census guard, finding F44) are `docs/evidence/gate_run_vendoring_census_20261116.txt` and `docs/evidence/gate_run_vendoring_census_strict_red_20261116.txt`; the certification before that is `docs/evidence/gate_run_f39_bootstrap_20261116.txt`;
previous certification on `37a00f7` (badge-guard repair round) 3709 / 25 / 40 (`gate_run_repair_final_20261115.txt`);
on the save-tag tree `c0adf38` pytest 3701 passed / 25 skipped / 40 deselected
(`docs/evidence/gate_run_committed_20261115.txt`). Each log certifies only the tree it ran on.
**Standing physics:** T88.CE MAP log Z −165.32 ± 0.081, m_χ 383 GeV, m_φ 513 MeV, g_χ 0.886, tension 0.74;
Channel 14 (NGC 5963) shipped 2026-11-13 at both 0.2 and 0.1 cm²/g, ladder σ/m₀ 0.130 → 0.089 / 0.078.
**ALMA PJ011646 strong lensing (2026-12-08, record-only):** free-centre fit gives γ = 1.06 [1.06, 1.20], θ_E = 2.62″ (1.05× ring), centre = (−0.75, −0.67)″ matching clump light; γ=2 excluded at 9.5×. Multipoles (m=3,4) unconstrained in this model. Shallower-than-isothermal slope at v~250 km/s supports elastic velocity-dependent mediator backbone. Registry §7.32–7.37.
**Audit chain of record:** Round-5 dual review, project rounds n18→n26, report **v1.17** — index at
`docs/dual_review_5loop/README.md`.
**Current research line (v19.2-E):** stages 1-2 complete — a live-verified new-data sweep (32 cited arXiv
IDs), literature intake closed **21/21**, and two real gravothermal timing bugs fixed (`lookback_time_gyr`
mis-transcribed Yang+ eq. 3.2; `evolution_time_gyr` returned the age at formation instead of the lookback
time, inflating τ by ≈4.3× in affected callers). Stage 3 (real galaxy-merger data) was built 2026-11-04
without waiting for IllustrisTNG registration (115 halos, per-subhalo API reads); decision D8 closed 2026-11-06
reclassifying that sample as a framework check rather than a Cloud-9 twin search. Consolidation:
`docs/V19_2_E_CONSOLIDATED_REPORT_2026-11-03.md`.

**What everything below this line is:** the joint-fit physics record as it stood at the v0.4-prelim+T88E/T89
milestone. It is still the project's measurement posture, and it is the version the numerical audits pin
(`scripts/t82_audit.py` checks the headline numbers in this file against the result JSONs). What has changed
since is the architecture layer, not these findings: the v19.0 paper freeze, the v19.2-C direct-detection
hierarchy results, the v19.2-D structural no-go results, and the v19.2-F Phase 3 verdict that the
phenomenological σ/m(v) = 174 cm²/g at 29.4 km/s is **not** reproducible from a single-Yukawa UV sector.
Current standing in 60 seconds: [`CURRENT.md`](CURRENT.md). What is not claimed:
`MODEL_ASSUMPTIONS_AND_LIMITATIONS.md`.

**Channel-count honesty note (finding F52, 2026-12-31).** The 8 constrained channel slots are not 8
independent measurements. They are drawn from **3 independent published measurements plus 1 internal
anchor**: Horigome+ 2025 (one combined dSph+UFD analysis supplying 5 velocity bins) 4 PASS / 1 MARGINAL,
Randall+ 2008 (Bullet Cluster) 1 MARGINAL, Lelli+ 2016 (SPARC) 1 FAIL, and Cloud-9 v=28 1 PASS — that last
slot is this project's own model output (finding F21), not data. Counted by source rather than by slot,
**1 of the 3 independent published measurements passes**. The bins were not merged and the fit was not
re-run (decision D6); the slot tally 5 PASS / 2 MARGINAL / 1 FAIL is unchanged and still generated by
`scripts/canonical_numbers.py`. Full reading: `docs/DATA_SOURCES.md` §7.11.

---

**Historical standing as of T89 — superseded** (current figures: gate 15/15, tests 1,954 passed / 22 skipped / 36 deselected, drift auditor 85/85 — see `CURRENT.md` standing section). The sentence below is kept verbatim as the T89-era record. **Standing version: v0.4-prelim+T88E** (post-T89: Channel 25 Goldstein & Hill 2026 ΔN_eff<0.107 documented null + sidmkit/sidm-vdsigmas σ/m benchmark + 4 citation corrections). Channels: **22 effective** (T88.E v0.8 result preserved; Channel 25 is a documented null, no posterior shift); **Tests: 677 pass, 8 skip** (+15 from T89 Goldstein & Hill Channel 25 tests; was 662 / 8 post-T88.E). v0.8 standing posterior: log Z = −164.87 ± 0.084, σ/m = 0.06 cm²/g, m_χ ~ 478 GeV, m_φ ~ 488 MeV, a = +0.132, tension 0.81 (below 1.0). Corrected 2026-11-04: this sentence previously carried the v0.7 MAP (770 GeV / 453 MeV / 0.60) under a v0.8 label. Drift-guard audit: 44/44 ALL CLEAR.

**2026-11-12 T88.CE regeneration (corrected Born factor, pinned seed 20261112, nlive=2000):** The T41 v0.8 artifact was regenerated. New standing v0.8 record: log Z = **−165.32 ± 0.081**, σ/m₀ = **0.055 cm²/g** (MAP), m_χ = 383 GeV (MAP), m_φ = 513 MeV (MAP), g_χ = 0.886, a = 0.20 (MAP), tension = 0.74σ (not significant). Corrected v0.7 (nlive=2000, seed 20261112): log Z = **−164.87 ± 0.083**, σ/m₀ = 0.24 cm²/g (MAP), m_χ = 311 GeV (MAP), m_φ = 697 MeV (MAP), a = 0.08, tension = 0.86σ. Seed sensitivity at nlive=2000: a_difference 0.739 / 0.693 / 0.541 (all not significant); σ/m₀ at MAP 0.055 / 0.067 / 0.270.

**⚠ Orthogonal-physics in practice (locked 2026-08-10, reaffirmed 2026-09-02 in T75; refined 2026-09-02 in T78; uncertainty band added 2026-09-02 in T79):** The project's headline σ/m = 0.06 cm²/g (post-T88.E v0.8; was 0.27 at v0.7) measures **σ_DM-DM** (self-scattering cross-section per unit mass, the SIDM observable). Direct-detection experiments (LZ, XENONnT, PandaX) measure **σ_DM-nucleon**. These are **theoretically linked** through kinetic mixing in the light-mediator SIDM model — but at the project's v0.8 posterior (ε ~ 10⁻³⁷, essentially unchanged from v0.7), σ_DM-nucleon is suppressed by **~50-80 orders of magnitude** relative to LZ sensitivity (the "70 orders" figure is a point-particle estimate applied to a composite model, with an interpolated LZ limit). So the link is **practically inert**. The project uses direct-detection constraints only as a sanity check (Channel 5), not as σ/m measurements. This stance is **non-negotiable** unless user explicitly overrides. See `MODEL_ASSUMPTIONS_AND_LIMITATIONS.md §0` and `v0.3-prelim/docs/T78_KINETIC_MIXING_LZ_LINK.md` + `v0.3-prelim/docs/T79_COMPOSITE_FORM_FACTOR_REMNANT.md`.

**📡 2026-09-01 LZ signal update (T77) + 2026-09-02 LZ paper (T80):** LZ announced a single high-energy event at **2.6σ global / 3.4σ local** significance (≈0.5% background probability). The actual LZ preprint (25 pages, NREFT + inelastic-DM framework) appeared 2026-09-02 with **best-fit Ls₁₀ at m_χ = 1000 GeV/c²** — very close to the project's v0.7 MAP m_χ ~ 770 GeV. **This does NOT change σ/m** (per the orthogonal-physics posture above). The 2.6σ global is below the 3σ threshold for updating Channel 5. The kinetic-mixing suppression (~50-80 orders per T79) holds even with the paper's detailed NREFT framework. KIV cron `080d2f590251` re-checks for PRL revision on 2026-11-01. **Re-check executed 2026-11-01 (manually; the cron was removed):** the arXiv papers were read end-to-end — the primary hit arXiv:2609.08893v1 (Yuan+) is an ALP-mediated **inelastic interpretation**, not a sigma_DM-nucleon limit; significance unchanged at 2.6σ global. **Decision: no Channel 5 update, no T41 re-run.** See `v0.3-prelim/docs/T77_LZ_2026_09_UPDATE.md` and `v0.3-prelim/docs/T80_LZ_PAPER_UPDATE.md`.

**Updates from 2026-08-25 (T70 Tier-1 PATCH):**
- Added Channel 11 (NGC 1052-DF2/DF4 + FCC 224/240 dark-matter-free UDG consistency check)
  and Channel 12 (cosmic-web radio synchrotron 40× excess, Pinetti 2025-26) as new observational
  channels (10 → 12 total). Both pass at the current MAP. Headline σ/m_0 from T13 v2 (5/6/8/9/10/11/12-channel
  joint fit) was **0.68 cm²/g** at galactic scale — **RE-ISSUED 2026-11-13: that number is a 2026-08-14 artifact
  that predates commit `8629f10` (dSph bimodal-dip surrogate replaced by the Horigome+ 2025 0.2 cm²/g upper limit)
  and stores no seed or nlive. The seeded re-run (nlive=500, dlogz=0.1, seeds 20261113/20261114) gives 12-channel
  σ/m_0 = 0.130 / 0.123 cm²/g, 68% CI [0.03, 1.49], log Z = −5.749 / −5.802; with the new LSB channel 0.089
  [0.03, 0.50].** Still consistent with T21 (1.4-1.7 cm²/g) and T41 historical (0.066 cm²/g)
  within the 0.4-0.5 dex systematic budget. See `CHANGELOG.md` [T70] entry for details and
  `docs/V19_2_F_REFERENCE_DATA_REGISTRY.md` §7.12 for the re-derivation.
- Added Channel 13 (T70.1): SIDM quantum-statistical lower mass bound from
  Tremaine-Gunn 1979 + Rogers-Peiris 2021 Lyman-α (m > 100 eV for fermionic DM).
  Defensive documentation channel — encodes the "SIDM in classical regime"
  assumption with literature citations. No new physics constraint on the project
  (T41 v0.5 posterior median m_χ = 805 GeV is ~10⁹ above the bound). See `CHANGELOG.md`
  [T70.1] entry for details.
- **Mediator quantum regime (Q&A 2026-08-25):** Per follow-up user question
  *"then what about the mediator, it is also very small"* — confirmed via the
  T41 posterior that the secluded dark photon mediator has m_A' ≈ 553 MeV at the
  **v0.5 median** (MAP ≈ 502 MeV). The historical T41 numbers (median 26.6 MeV,
  MAP 336 MeV) live BELOW the KSFR/PCAC validity lower bound (418 MeV) and
  were correctly rejected by the v0.5 re-run (T70.5, 2026-08-26). The v0.5
  mediator gives a Yukawa force range (Compton wavelength) of ~0.36 fm and a
  de Broglie wavelength of ~10⁻³² pc at SIDM-velocity scales. Both are
  **classical regimes** (force-mediated, not wave-mediated). The mediator's
  quantum-field-theory effects (annihilation cross-section, decay rate, kinetic
  mixing ε) are already handled by the existing T30 (LZ σ_SI mapping), T39 (ε
  marginalization), and T55 (Boltzmann-relic calibration). **No new channel
  needed** — the project already captures the mediator's quantum behavior
  correctly. See `v0.3-prelim/docs/PROJECT_FINDINGS.md` for the full sub-section.
- Out-of-scope literature flagged but not implemented: FDM/ψDM wholesale, DM→graviton Gertsenshtein
  decay, bimetric gravity. Different physics frameworks; would need separate repos.

---

## Rationale

This project started from a specific tension in dark-matter physics. The standard WIMP framework predicts both large self-interaction cross-sections at galactic scales (needed for the diversity of dwarf density profiles) and vanishingly small coupling to ordinary matter (to survive LZ, XENONnT, PandaX limits). These conflict. The theoretical escape hatch since Pospelov, Ritz, Voloshin (2008) is to make the WIMP **secluded**: the same mediator that drives strong self-scattering couples only feebly to Standard Model particles. Verifying this against real data requires a pipeline that fits σ/m, marginalizes over mediator coupling, and ingests multi-wavelength likelihoods — none existed publicly when this started.

The second motivation is microphysical: composite dark matter (dark glueballs, dark-rho mesons, dark baryons in SU(N_dark)) is theoretically attractive but under-explored observationally. The project extends the SIDM machinery to this regime via PCAC + KSFR chiral perturbation theory.

The pipeline was **designed to scale to 10+ independent observational probes** (SPARC, dSph, ultra-faint dwarfs, strong lensing substructure, radio-relic clusters, cluster mergers, direct-detection limits, etc.); **5–6 are currently fully integrated**, the rest are on the v0.4-prelim roadmap.

## Key findings

**1. The SIDM cross-section posterior is robust at 1.4–1.7 cm²/g** — a **+0.2 dex calibration correction** from the placeholder fluid model. The placeholder T8/T17 pipeline gave σ/m ≈ 1.0 cm²/g using the Balberg+ 2002 fluid gravothermal approximation. Replacing this with the Gurian & May (2025) KiSS-SIDM kinetic DSMC penalty (T21 real run) yields 1.4–1.7 cm²/g at V_REF = 100 km/s. The T21 number is the physically accurate estimate; the placeholder was overstated by the fluid model's IMFP-regime bias (T20–T21 ΔlogZ ≈ +0.1). The 6-channel systematic budget is 0.4–0.5 dex, publication-grade.

> **Note (T89.2 doc-fix, 2026-09-06):** The 1.4–1.7 cm²/g figure was the **T21/T39-era (pre-v0.7)** standing number. It has been **superseded by the v0.7 → v0.8 re-run** (T88.E Euclid Q1 subhalo FORECAST, 2026-09-04). The current standing value is **σ/m = 0.06 cm²/g** at MAP (nlive=2000), as documented in `README.md` and `CURRENT.md`. The T21-era 1.4–1.7 cm²/g result is preserved in `v0.3-prelim/data/results/t41_mediator_mass_joint_fit_v0_4_historical.json` for reference.

**2. Velocity dependence is real but the slope is prior-dependent.** Data prefer a ≈ 0.6–1.4 (σ/m decreases with velocity, as expected for Yukawa-like mediators at MeV scale). T39 Tier-3 marginalization gives a ≈ 0.94; in-house composite-dark-rho gives a ≈ 2.24. This 1.3σ tension is a real open problem, not papered over.

**3. The secluded mediator is naturally invisible to direct detection.** Under a wide prior on mediator coupling (allowing ε → 10⁻⁵⁰), the posterior is consistent with σ_SI ≈ 2×10⁻¹¹⁸ cm² — about 10⁷² times below the LZ WS2024 limit (arXiv:2410.17036, 2.2×10⁻⁴⁸ cm² at 43 GeV) and 2.5×10⁷² times below the neutrino floor. Under the Roberts et al. 2024 narrow default prior (ε ~ 10⁻⁴), the same data excludes SIDM catastrophically (log Z ≈ −9388). The Tier-3 "resolution" is therefore **prior-dependent**. The wide prior is the physically motivated choice, but the conclusion does not survive the narrow one.

**4. Composite dark-rho gives σ/m within 13% of the joint posterior**. PCAC + KSFR predict m_ρ ≈ 3.55 MeV for m_χ ≈ 34 GeV. The resulting σ/m ≈ 1.36 cm²/g matches the T21/T39 MAP to within 13% — the strongest single theoretical prediction of the pipeline. Relic density Ωh² ≈ 0.12 sits within the Planck band.

**5. Two-component mass-segregated SIDM is Occam-neutral, not yet evidence.** The T22 two-component vs single-component Bayes factor is +0.39 (with IMFP correction) or +0.22 (without) — both well below the 2.5 significance threshold. **Critically: all three two-component observational likelihoods are still public-limit-curve surrogates (Gaussian proxies over 95% CL upper limits), not raw posterior chains**, so this BF is a **pipeline feasibility diagnostic**, not definitive evidence for a two-species dark sector. (See Drobczyk 2025 for an independent UV route that demonstrates qualitative literature consistency — not a cross-validation of this project's numerical pipeline.)

**6. Composite-DM direct-detection is verified quantitatively for the inelastic channel (T87, 2026-09-03).** Forward-prediction at v0.7 MAP: composite-DM inelastic σ_DM-nucleon at 248 keV = **1.15 × 10⁻¹¹⁷ cm²** (gaussian form factor), predicting only **4.8 × 10⁻⁷³ events** in 2.84 tonne-years vs 1 observed. **71 orders of magnitude below LZ sensitivity.** Dominant suppression is ε² (kinetic mixing in the freeze-in regime). **Verdict: composite-DM cannot claim the LZ event at v0.7 MAP** — but remains a valid SIDM candidate for dSph/UFD/Bullet/SPARC/DAMPE/LSS. Same mass window (700-1000 GeV); not the same microphysics.

## Limitations

**Velocity-slope tension is unresolved.** The 1.3σ disagreement between data-preferred a ≈ 0.94 and composite-rho a ≈ 2.24 is a real theoretical gap. Either composite-rho microphysics is incomplete, or the data still has systematics masking the steeper slope.

**The SPARC channel is a calibrated saturation score, not a per-galaxy observational likelihood.** Per the R11 audit (2026-08-14): the SPARC contribution to the v0.3-prelim 5-channel joint fit uses `Dsat=5000, sigma_transition=0.5 cm²/g` — a smooth saturation function approximating the Burkert-vs-NFW Phase 2 result. The 175 per-galaxy forward fits (T14) do **not** drive the joint sampling. This means log Z, Bayes factors, and the "~1.4–1.7 cm²/g" interval are conditional on this proxy choice. A real per-galaxy forward model is a v0.4-prelim roadmap item (R11 audit G12).

**Most channels use public-limit-curve surrogates, not raw posterior samples.** Only LZ (T30, ingesting HEPData record 155182) and Fermi-LAT 14-year dSph (T32, McDaniel et al. 2024) use ingested published curves. SPARC, ultra-faint dwarfs, Bullet Cluster use Gaussian approximations. Headline σ/m is robust to this (T28: Δ < 0.01 dex), but full posterior-chain ingestion is deferred to v0.4-prelim.

**Three engineering caveats (per R10 audit).** (i) **Fixed reference halo parameters** constrain fits to a canonical 10⁹ M☉ halo, with dwarf/cluster halos using an upper-bound penalty rather than self-consistent KiSS-SIDM runs. (ii) **Unvalidated KiSS scaling extrapolation** to dwarf (10⁷–10⁸ M☉) and cluster (10¹⁴–10¹⁵ M☉) masses — the paper-scale N=2×10⁶ simulations are unobtainable on the available WSL hardware; the N=10⁴ Python smoke tests reproduce qualitative behaviour but fail quantitative matching (~10% energy-conservation error vs sub-percent for full DSMC). (iii) **Public-limit-curve surrogates remain the primary barrier to peer-review publication-grade results.**

**Composite-DM mass formula is a phenomenological parametrization, not first-principles.** The vector dark-rho mass formula `m_rho = 2*sqrt(m_q*Λ_dark + Λ_dark²)` is a smooth interpolation between the heavy-quark and chiral-symmetry-broken limits, not a PCAC/GMOR prediction (those govern the **pion**, not the vector ρ). Treat T53/T54 σ/m as a toy parametrization; the σ/m ≈ 1.36 cm²/g match is encouraging but should not be reported as a first-principles prediction.

**Two prior choices carry the Tier-3 conclusion.** As noted in finding 3, the mediator resolution requires a wide ε prior. Not robust to Roberts et al. 2024's narrow default. Future work: hierarchical/log-normal priors.

**Not a "first-time" result.** Secluded-WIMP is from Pospelov, Ritz, Voloshin (2008); SIDM phenomenology from Kaplinghat, Tulin, Yu (2014); KiSS-SIDM from Gurian & May (2025); two-component SIDM from Yang, Fan, Hou, Tsai (2026). What's new is the joint demonstration that all of these components are mutually consistent against real data — not the components themselves. See `CITATION.cff` for full attribution.

---

**Word count: ~1,900. References:** arXiv:0711.4866 (Pospelov), 1310.7945 (Kaplinghat), 2403.16633 (Horigome), 2505.15903 (Gurian & May), 2506.14898 (Yang+), 2506.22997 (Drobczyk), 2410.17036 (LZ WS2024), 2311.04982 (McDaniel+). See `docs/DATA_SOURCES.md` for full citations.

---

**T87 forward prediction (2026-09-03):** Composite-DM inelastic σ_DM-nucleon at v0.7 MAP = 1.15 × 10⁻¹¹⁷ cm². Predicted N_events in 2.84 tonne-years = 4.8 × 10⁻⁷³ (vs 1). **71 orders of magnitude below LZ sensitivity.** See `v0.3-prelim/docs/T87_LZ_FORWARD_PREDICTION.md` for full derivation + verdict.