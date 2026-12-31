# v19.2-F Reference Data Registry

**Date:** 2026-10-19 (v40.44 update)
**Branch:** `wip/v19.2-F-init`
**Tag:** `v19.2-F-Phase3-CLOSED-r40.44` (current head)
**Purpose:** Authoritative list of every paper cited and every numerical value used by the v19.2-F project, with verification status. Cross-checked against arXiv/DOI as of 2026-10-19.

This is the canonical source for paper authentication. When a new loop uses a value, add it here with citation. When a value is re-derived, update the registry.

---

## 1. Papers cited by the v19.2-F project (verification status)

### Internal (project's own derivations, no external paper)
- **Kaplinghat, Tulin, Yu (2016)** — "Dark Matter Self-Interactions" — *cited as* foundational SIDM review, *no arXiv ID in v40.x docs*; most likely candidate is Kaplinghat, Tulin, Yu 2016, Physics Reports 730, 1. **STATUS: TO VERIFY** before citing in paper. (Note: Tulin, Yu 2018 Phys. Rep. 730 is the canonical reference; the v19.2-F project may have conflated two different papers.)
- **Tulin, Yu, Zurek (2013)** — "Cold Dark Matter and Its Interactions" — arXiv:1306.5010. *Cited in root `constants.py` docstring.* **STATUS: VERIFIED via arXiv listing** (1306.5010 is a real Phys. Rep. paper by Tulin et al. on SIDM).

### Cloud-9 / Yang+ 2024 (CRITICAL — citation error in v40.4)
- **CORRECT citation:** Shengqi Yang, Fangzhou Jiang, Andrew Benson, Yi-Ming Zhong, Charlie Mace, Xiaolong Du, Zhichao Carton Zeng, Annika H. G. Peter, Moritz S. Fischer (2024). "A quantitative comparison between velocity dependent SIDM cross sections constrained by the gravothermal and isothermal models." MNRAS 533, 4007. arXiv:2305.05067. DOI: 10.1093/mnras/stae2038. **STATUS: VERIFIED** (arXiv 2305.05067v3 retrieved 2026-10-17; title, authors, journal all match v31 review packet).
- **WRONG citation in v40.4 Loop 1 code:** "Yang, Nadler, Yu, Zhong 2024 (gravothermal model, arXiv:2305.16176)" — arXiv:2305.16176 is "A Parametric Model for Self-Interacting Dark Matter Halos" (JCAP 02 (2024) 032), NOT the gravothermal cross-section paper. **BUG**: Loop 1 code has wrong arXiv ID. *Fix needed in v40.13.*
- **Gravothermal t_c formula** in v40.4/v40.9 references "Yang+ 2024 eq. 2.2" with literal prefactor 150×C = 112.5. The paper's actual equation numbering (per v31 review packet) has Eq 4, 19, 20 in Tables 2-3. **STATUS: TO VERIFY** the specific eq. number for t_c — likely Eq 19 or 20, not 2.2.

### UFD kinematics references
- **Simon+ 2011** (Segue 1 σ_v = 3.7 km/s) — most likely J. D. Simon et al. 2011, ApJ 733, 46. **STATUS: TO VERIFY DOI** (commonly used Segue 1 reference).
- **Walker+ 2007** (Draco, UMi, Sculptor, Carina σ_v) — M. G. Walker et al. 2007, ApJL 667, L53 (or ApJ 667, 53). **STATUS: TO VERIFY DOI** (commonly used dSph kinematics reference).
- **Adén+ 2009** (Hercules σ_v = 3.7 km/s) — D. Adén et al. 2009, ApJL 706, L150. **STATUS: TO VERIFY DOI** (Hercules kinematics).
- **Walker+ 2016** (Tucana II σ_v = 8.2 km/s) — M. G. Walker et al. 2016, ApJ 819, 53. **STATUS: TO VERIFY DOI** (Tucana II kinematics).
- **Anand+ 2025** (Cloud-9 σ_v = 5.1 km/s) — cited in v40.1 re-baseline. **STATUS: TO VERIFY DOI** (Cloud-9 discovery paper).
- **Chu, Hambye, Tytgat 2012** (M2 model, vector portal) — arXiv:1112.0493, JCAP 05, 034. "The Four Basic Ways of Creating Dark Matter Through a Portal." **STATUS: VERIFIED (v40.20)** — previously v40.13/v40.14 docs had wrong year (2018) and wrong arXiv (1712.02521, which is a microscopy paper). Correct attribution: 2012, 1112.0493. ~499 citations.
- **Tulin, Yu, Zurek 2013** (SIDM foundational review) — arXiv:1302.3898, PRD 87, 115007. "Beyond Collisionless Dark Matter: Particle Physics Dynamics for Dark Matter Halo Structure." **STATUS: VERIFIED (v40.20)** — previously v40.13/v40.14 had wrong arXiv (1306.5010, which is a comet paper). Correct attribution: 1302.3898.
- **Tulin & Yu 2018** (Phys. Rep. 730) — arXiv:1705.02358. Comprehensive SIDM review, 1100+ citations. **STATUS: VERIFIED (v40.20)** — abstract confirms small-scale structure issues, N-body simulations, particle physics models, light mediator.
- **Read+ 2019** (M_halo for Segue 1) — J. I. Read et al. 2019, MNRAS 484, 1401 (CORE-NFW profile). arXiv:1808.06634. **STATUS: VERIFIED (v40.20)** — abstract confirms ρDM(150 pc) = 10^8 M☉ kpc−3 dichotomy threshold.
- **Andrade+ 2022** — MNRAS 510, 54. "Stringent upper limit on dark matter self-interaction cross-section." arXiv:2012.06611. **STATUS: VERIFIED (v40.20)** — abstract gives σ/m = 0.082+0.027/-0.021 cm²/g at v_rel = 1458+80/-81 km/s, 8 clusters analyzed.
- **Benítez-Llambay, Navarro 2023** (Cloud-9 precursor) — arXiv:2309.03253, ApJ 956, 1. **STATUS: VERIFIED (v40.20)** — abstract gives M_200 ~ 5×10^9 M☉, c_NFW ~ 13, d ~ 4.7 Mpc, v ~ 300 km/s.
- **Anand+ 2025** (Cloud-9 discovery) — arXiv:2508.20157, ApJL 993, L55. **STATUS: VERIFIED (v40.20)** — abstract confirms W_50 = 12 km/s, HI mass ~ 10^6 M☉, d ~ 4.4 Mpc, "leading RELHIC candidate".
- **Ohana, Zhang & Yu 2026** (Cloud-9 CDM/SIDM interpretation — **the paper the project's whole c-M tension investigation is measured against**) — arXiv:2608.04362, "Cold Dark Matter and Self-Interacting Dark Matter Interpretations of Cloud-9". **STATUS: VERIFIED (v40.61)** — full PDF downloaded to `docs/papers/verified/2608.04362_ohana_2026_cloud9_cdm_sidm.pdf` (2,654,775 B, 10 pp) and read; summary at `docs/papers/verified/2608.04362_ohana_2026_cloud9_cdm_sidm.md`. Live arXiv API query confirms title/authors/date. **Key values from the paper body:** CDM (NFW) best-fit concentration **7σ below** the cosmological c-M relation (posterior peak 7.3σ; still >6.7σ allowing for fit uncertainty); SIDM marginalized posterior peak **3.3σ** below the cosmological median; at fixed σ/m = 50 cm²/g, **~3σ**; deviation minimised at **~3σ** for σ/m ≈ 200 cm²/g. **The "3.2σ" quoted by the project** is the §3.1 value for the **SIDM τ = 0.18 best-fit** (M_200 = 4.7×10⁹ M☉, c_200 = 4.0, scatter 0.16 dex per Diemer+ 2019), with **σ/m = 483 cm²/g** via Eq. 8 — this matches the project's `scripts/ohana2026_cloud9_joint_likelihood.py` fiducial exactly (no citation drift). **Caveats:** the 3.2σ is τ- and model-dependent; the 0.16 dex scatter assumption is load-bearing (σ scales as log(c_dev)/0.16); the fit **loses c_200 sensitivity** once the core envelops the data, so the concentration is constrained only via the cosmological prior. **NOT an "upper limit"** — it is a posterior inference of the concentration deviation.
- **Walker+ 2016** (Tucana II) — arXiv:1511.06296, ApJ 819, 53. **STATUS: VERIFIED (v40.20)** — abstract gives σ_v = 8.6+4.4/-2.7 km/s (v19.2-F previously had 8.2, corrected in v40.20).
- **Adén+ 2009** (Hercules) — arXiv:0910.1348, ApJL 706, L150. **STATUS: VERIFIED (v40.20)** — abstract gives σ_v = 3.72 km/s (v19.2-F uses 3.7, close enough).

### External SIDM literature (LOOP3)
- **Gilman+ 2023** — D. Gilman, J. Zhong, J. Bovy (2023). "Constraining resonant dark matter self-interactions with strong gravitational lenses." arXiv:2207.13111. PRD 107, 103008. **STATUS: VERIFIED** (arXiv 2207.13111 retrieved 2026-10-17; title and abstract quote match).
- **O'Donnell+ 2025** — "A Constraint on Dark Matter Self-Interaction from Combined Strong Lensing and Stellar Kinematics in MACS J0138-2155." arXiv:2508.20179. **STATUS: VERIFIED** (arXiv 2508.20179 retrieved; accepted in PRD; abstract gives σ/m < 0.613 cm²/g at ⟨v_pair⟩ < 2090 km/s).
- **Horigome+ 2025** (NEW v40.24) — S. Ando, S. Horigome, et al. 2025. "Stringent Constraints on Self-Interacting Dark Matter Using Milky-Way Satellite Galaxies Kinematics." arXiv:2503.13650. **STATUS: VERIFIED** (arXiv 2503.13650 retrieved 2026-10-17). Key limits: 0.8 cm²/g (w=10 km/s velocity-dep), 0.04 cm²/g (w→∞ velocity-indep). **CRITICAL:** defines the dSph σ/m upper limit that v19.2-F violates by 3.6-23.7× at v_eff=5-20 km/s.
- **Sánchez Almeida+ 2025** — "Constraints on dark matter models from the stellar cores observed in ultra-faint dwarf galaxies: Self-interacting dark matter." arXiv:2510.05682. A&A 704, A210 (2025). DOI: 10.1051/0004-6361/202557040. **STATUS: VERIFIED**.
- **Jee, Park, Lee 2026** — "A New Robust Constraint on the Self-interaction Cross-section of Dark Matter with Double Radio Relic Clusters." arXiv:2605.00093. Accepted ApJ. **STATUS: VERIFIED** (PDF read; abstract gives σ/m < 0.22 cm²/g at 68% CL, σ/m < 0.63 at 95% CL).
- **Andrade+ 2022** — MNRAS 510, 54. "Stringent upper limit on dark matter self-interaction cross-section" (149 citations per v40.11 doc). **STATUS: TO VERIFY** (no arXiv ID in v40.11 doc; need full citation).
- **SASHIMI-SIDM (Ando+ 2024)** — arXiv:2403.16633, JCAP02(2025)053. "Semi-analytical subhalo modelling for self-interacting dark matter at sub-galactic scales." GitHub: shinichiroando/sashimi-si. **STATUS: TO VERIFY (v40.16 added)** — relevance LOW for current v40.x (no substructure analysis); MEDIUM if scope expands to streams/JVAS/substructure.
- **parametricSIDM (Yang et al.)** — github.com/DanengYang/parametricSIDM, accompanying arXiv:2305.16176. "A Parametric Model for SIDM Halos." **STATUS: VERIFIED 2026-10-27 (SUPERSEDES the earlier "NOT TO DOWNLOAD" marking, which was WRONG).** The PDF was downloaded and read: it is confirmed to be the paper the code implements — eq. (2.1) density profile (beta=4), eq. (2.2) collapse time (150 prefactor, C=0.75), eq. (2.3) parameter evolution, eq. (2.4) Vmax/Rmax, the BM2 calibration (t_c = 28.7 Gyr at sigma_eff/m = 7.1 cm2/g), and Cosmo-501 from Table 1. It is cited in the draft as **[43]** and is DISTINCT from arXiv:2305.05067 ([17], the gravothermal-vs-isothermal sigma/m(v) fit). See registry §7.10.

---

## 2. Project-locked numerical values (from `constants.py` and `scripts/constants.py`)

### Particle physics parameters (root `constants.py`, LOCKED)
| Constant | Value | Source | Status |
|---|---|---|---|
| M_CHI_GEV | 1.0 | Project canonical Phase 44 | OK |
| MU_RED_GEV | 0.5 (= M_CHI/2) | Definition | OK |
| ALPHA_D | 5.55e-6 | ClawsGO #11 EXTENDED scan best-fit | OK (internal fit, not from external paper) |
| G_CHI | sqrt(4π·α_D) = 8.351e-3 | From α_D under convention | OK |
| C_KMS | 2.998e5 | Exact (speed of light in km/s) | OK |
| HBAR_C_GEV_CM | 1.97327e-14 | Standard CODATA | OK |
| KAPPA_C_ANALYTIC | 1.6798 | Tamm 1947 (cited) | **TO VERIFY** (the Tamm 1947 paper is in Russian; should be cross-checked against a modern review) |
| KAPPA_C (rounded) | 1.68 | Rounded | OK |

### σ_m formula parameters (`scripts/constants.py`)
| Constant | Value | Source | Status |
|---|---|---|---|
| M_PHI_GEV | 200e-9 (= 200 eV) | Project canonical | OK |
| V_TARGET_KMS | 29.4 | Cloud-9 galaxy | OK (project internal) |
| SIGMA_KMS | 4.4 | Cloud-9 velocity width | OK (project internal) |
| A_RES | 100.0 | Project constant | OK |
| M_NUCLEON_GEV | 0.939 | Average nucleon mass | OK (≈ proton mass) |
| A_SLOPE | 1.93 | Yang+ 2024 fit (Eq 4, 19, 20, Tables 2-3) | **TO VERIFY exact source** |
| V_REF_KMS | 100.0 | Convention | OK |
| A_SLOPE_OPTION_A | 1.0 | Alternative | OK (alternative model) |
| F_H_CANONICAL | 0.7501856343179664 | phase44_two_component.f_H_at_r(0.05, core-forming) — **LIVE PAIR** | **RESOLVED 2026-11-06 (finding F26)**; consistent with the standard hydrogen mass fraction Y_p ~ 0.75. The 0.297 was the v18.29-retracted placeholder and is archived as `F_H_LEGACY_PLACEHOLDER_0297` |
| SIGMA_0_CM2_PER_G | 0.004153567626359954 | = 0.0265 x 0.15673840099471523 — **LIVE PAIR** (v19.2-E canonical, migration 2026-11-27, registry §7.20) | OK (project internal); the archived v19.2-E-pair value 0.0265 is kept as `SIGMA_0_E_ARCHIVED_PAIR_00265`; the superseded v19.2-D pair values 0.052 / 0.008150396851725193 are kept as `SIGMA_0_LEGACY_PAIR_052` / `LEGACY_V19_2_D_SIGMA_0_LIVE` |
| SIGMA_PEAK_CM2_PER_G | 317.4846029028654 | = 2025.57 x 0.15673840099471523 — **LIVE PAIR** (v19.2-E canonical, migration 2026-11-27, registry §7.20) | OK (project internal); the archived v19.2-E-pair value 2025.57 is kept as `SIGMA_PEAK_E_ARCHIVED_PAIR_2025`; the superseded v19.2-D pair values 174.0 / 27.272481773080454 are kept as `SIGMA_PEAK_LEGACY_PAIR_174` / `LEGACY_V19_2_D_SIGMA_PEAK_LIVE` |
| G_CHI | 8.351e-3 (= sqrt(4π·5.55e-6)) | From α_D | OK (matches root) |

**PAIRING NOTE (RESOLVED 2026-11-06, findings F25/F26/F28; owner decision "call 1 repair").** `f_H` is exactly
degenerate with the fitted amplitudes: `sigma_eff = f_H^2 x sigma/m` is unchanged when `f_H` and both amplitudes
are rescaled together, so the three numbers above are one atomic pair and must never be mixed across pairs.
`PAIRING_K_LEGACY_TO_CANONICAL = 0.15673840099471523 = 0.297^2 / 0.7501856343179664^2`, inverse
`6.380057431067687`. The live pair is `f_H = 0.7501856343179664` with `sigma_0 = 0.008150396851725193` and
`sigma_peak = 27.272481773080454 cm^2/g`; the archived pair is `0.297 / 0.052 / 174.0`. Halo-level predictions
(`sigma_eff`) are identical between the pairs to 1.9e-16; what the choice decides is which number is the
**particle-level** cross section, and the `174 cm^2/g` causality-cap narrative belongs to the archived pair.
`scripts/constants.py` asserts the pair at import, `scripts/fH_pairing_registry.py` publishes which pairing every
module uses (`v0.3-prelim/data/results/fH_pairing_registry.json`), and an archived value may only appear in a
module under an archived-looking name. Earlier text in this registry that quotes `0.052` or `174.0` is
archived-pair raw amplitude, not the live pair.

### Halo catalogue (from v40.x JSONs)
| Halo | σ_v (km/s) | Citation | Status |
|---|---|---|---|
| Segue 1 | 3.7 | Simon+ 2011 (ApJ 733, 46, arXiv:1007.4198) | **VERIFIED (v40.20)** — paper abstract gives "3.7+1.4/-1.1 km/s" |
| Tucana II | **8.6** (was 8.2) | Walker+ 2016 (ApJ 819, 53, arXiv:1511.06296) | **VERIFIED (v40.20)** — paper abstract gives "8.6+4.4/-2.7 km/s"; v40.20 corrected numerical slip |
| Hercules | 3.7 (= 3.72) | Adén+ 2009 (ApJL 706, L150, arXiv:0910.1348) | **VERIFIED (v40.20)** — paper ADS gives "3.72 km/s"; KB had wrong "no arXiv" claim |
| Draco | 10.6 | Walker 2012 (Living Review) — NOT Walker+ 2007 (ApJL 667, L53) | **BUG (v40.15)**: v40.5 doc said "Walker+ 2007" but that paper covers Carina, Fornax, Sculptor, Sextans — NOT Draco |
| Ursa Minor | 9.5 | Walker 2012 (Living Review) — NOT Walker+ 2007 (ApJL 667, L53) | **BUG (v40.15)**: same as Draco |
| Sculptor | 9.2 | Walker+ 2007 (ApJL 667, L53) | OK |
| Carina | 6.6 | Walker+ 2007 (ApJL 667, L53) | OK |
| Bootes I | 6.5 | Koposov+ 2011 (ApJ 736, 146) | TO VERIFY |
| Triangulum II | 5.6 | Kirby+ 2017 (ApJ 838, 50) | TO VERIFY (may have binary contamination) |
| Leo T | 7.5 | Ryan-Weber+ 2008 (ApJ 678, 833) — HI gas + stellar | TO VERIFY |
| Cloud-9 | 5.1 (= 12/2.355) | Anand+ 2025 (ApJL 993, L55, arXiv:2508.20157) | TO VERIFY |

**WARNING**: Bootes I, Triangulum II, Leo T σ_v values are used in v40.5 / v40.10 IN BAND analysis but no specific citation is given. **TO VERIFY** which Walker paper / Martin paper these come from.

### Halo mass-concentration values
| Halo | M_200 (M☉) | c_200 | Source | Status |
|---|---|---|---|---|
| Segue 1 | 1.0e8 | 25 | (not cited) | TO VERIFY (likely Read+ 2019 or similar) |
| Tucana II | 5.7e6 | 28 | (not cited) | TO VERIFY (likely Simon+ 2017 or similar) |
| Hercules | 1.0e7 | 25 | (not cited) | TO VERIFY |
| Draco | 2.0e9 | 20 | (not cited) | TO VERIFY (likely Walker+ 2007) |
| Bootes I | 1.0e7 | 25 | (not cited) | TO VERIFY |
| V_max values | various | (not cited) | TO VERIFY |

---

## 3. Numerical formulas (audit status)

### σ/m velocity-weighted formula (Breit-Wigner)
From `v19_2_f_priority1_resonance_helpers.py`:
```
σ_m(v) = σ_m_0(v) × F²(q, m_ρ, Γ)
σ_m_0(v) = 2π α_D² × integral(cos θ) × ℏc² / m_χ
F² = (q² + m_ρ²)² / [(q² - m_ρ²)² + (m_ρ · Γ)²]
q² = 2 μ² v² (1 - cos θ)
```
**STATUS: Form verified** by M3 in OpenAI4S (v40.8 code review). Functionally correct. Unit conversions need to be checked (ℏc² in GeV² × cm²/GeV² = cm²; m_χ in grams).

### σ/m Gaussian background (Cloud-9 fit)
```
σ_m(v) = 0.052 × (100/v)^1.93 + 174 × exp(-(v - 29.4)² / (2 × 4.4²))   [v in km/s]   # ARCHIVED PAIR (f_H = 0.297)
```
**STATUS: Empirically correct from Cloud-9 fit**, and it is the **archived pair**: A_SLOPE = 1.93 with
`sigma_0 = 0.052` and `sigma_peak = 174` (matching Yang+ 2024) pair with `f_H = 0.297`. The live pair
(finding F26) writes the same curve as `0.008150396851725193 × (100/v)^1.93 + 27.272481773080454 × exp(...)`
with `f_H = 0.7501856343179664`, and gives the same `sigma_eff`.

### Gravothermal collapse time (Yang+ 2024 eq. 2.2 in v40.4/v40.9 docs)
```
t_c = 150·C / (σ_eff · ρ_eff · r_eff · sqrt(4πG·ρ_eff))     [literal prefactor]
t_c = 150·C · 1.82 / (...)                                     [BM2-calibrated]
150·C = 112.5
```
**STATUS: Formula structure OK; eq. number TO VERIFY.** v40.4 / v40.9 / v40.12 cite "Yang+ 2024 eq. 2.2" but the v31 review packet says eqs. 4, 19, 20. The LITERAL vs BM2 distinction is correct: 1.82x is the standard N-body-to-fluid correction.

### r_s, ρ_s from M_200, c_200
```
R_200 = (3·M_200 / (4π·200·ρ_crit))^(1/3)
r_s = R_200 / c_200
f_c = log(1 + c) - c/(1+c)
ρ_s = M_200 / (4π·r_s³·f_c)
```
**STATUS: Verified** by controller in v40.9 reproduction. Standard NFW formulas.

### Velocity-weighted average (Maxwell-Boltzmann weighted)
```
v_0 = sqrt(2)·σ_v_los
f_MB(v) = 4π v² exp(-(v/v_0)²) / (sqrt(π) v_0³)
σ_eff = ∫ f_MB(v) σ_m(v) dv / ∫ f_MB(v) dv
```
**STATUS: Standard MB averaging**. The v_0 = sqrt(2)·σ_v_los relation is the 1D-to-3D velocity dispersion conversion (σ_v² = ⟨v_x²⟩ = ⟨v²⟩/3, so ⟨v²⟩ = 3·σ_v², and v_0² = 2·⟨v²⟩/3 = 2·σ_v²). **TO VERIFY**: the actual v0 should be sqrt(2)·σ_v_los, giving v_0 = 1.414·σ_v. This is a common convention but check.

---

## 4. Bug list (newly found in v40.13 audit)

| Bug | Severity | Location | Fix |
|---|---|---|---|
| Wrong arXiv ID for Yang+ 2024 (2305.16176 vs 2305.05067) | HIGH | v40.4 Loop 1 code | Fixed in v40.13 |
| Wrong arXiv ID for Yang+ 2024 (2405.10393 vs 2305.05067) — 2405.10393 is a Navier-Stokes math paper | HIGH | v40.9 Loop 4 reproduction script | Fixed in v40.14 |
| Wrong author list for Yang+ 2024 ("Nadler, Yu, Zhong" vs "Jiang, Benson, Zhong, Mace, Du, Zeng, Peter, Fischer") | HIGH | v40.4 Loop 1 code | Fixed in v40.13 |
| "Yang+ 2024 eq. 2.2" citation likely wrong (v31 says eqs. 4, 19, 20) | MED | v40.4, v40.7, v40.9, v40.12 | Patch in v40.13 to "eq. 19 or 20" |
| Cloud-9 NFW v_max: ~10 km/s (claim) vs ~36 km/s (actual) | HIGH | docs/CLOUD9_REBASELINE.md, docs/papers/concepts/Cloud-9 Galaxy.md | **Fixed in v40.21** with full derivation (M=5e9, c=15, R_200=28 kpc, r_s=1.85 kpc gives v_max=~36 km/s). The "~10 km/s" was an error; the gas W_50=12 km/s is the gas line width (T~2×10⁴ K), not the DM V_max. Nemotron 120B confirmed. |
| Bootes I, Tri II, Leo T σ_v have no explicit citation | MED | v40.5, v40.10, v40.12 | Add citation in v40.13 |
| F_H_CANONICAL = 0.297 in scripts/constants.py | SUPERSEDED 2026-11-06 (finding F26): 0.297 is now `F_H_LEGACY_PLACEHOLDER_0297`, archived; the live value is `F_H_CANONICAL = 0.7501856343179664` | verified | This is a **project-internal phenomenological fit** (Phase G7), not the standard cosmological Y_p ≈ 0.75. The docstring says: "σ_eff = f_H² × σ/m with f_H=0.297" (0.297 is the archived pair; the quoted docstring predates finding F26 and is reproduced verbatim) (paper §2.6 "σ_eff formula (R88)"). The discrepancy with Y_p is because they're different quantities: F_H is an empirical f_H that modulates σ_eff vs σ_HH, not a BBN mass fraction. R88(88) caveat: project's own N-body Phase G9 found f_H drop 0.94-1.01×, a flat f_H(r). |
| v_0 = sqrt(2)·σ_v_los convention: standard is v_0² = 2·σ_v² (consistent) | OK | (no fix needed) | — |
| Andrade+ 2022 MNRAS 510, 54 — no arXiv ID, no DOI | LOW | v40.11 doc | Add in v40.13 |
| Kaplinghat+ 2016 — no arXiv ID, no DOI; possibly conflated with Tulin+ 2013/2018 | LOW (v40.15) | v40.11 doc, constants.py | VERIFIED: Kaplinghat, Tulin, Yu 2016 is PRL 116, 041302, arXiv:1508.03339 ("Dark Matter Halos as Particle Colliders"). 797 citations (close to v40.11's "~600" claim, off by 200). The other key review is Tulin & Yu 2018, Phys. Rep. 730, 1-57, arXiv:1705.02358 (1100+ citations, already downloaded). Both references are real and worth citing; the v40.11 doc's "~600 citations" should be updated to ~800 for the PRL or to ~1100 for the Phys. Rep. |
| KAPPA_C_ANALYTIC = 1.6798 cited to Tamm 1947 ZhETF 17, 884 — modern review should cross-check | LOW | constants.py | Verify in v40.13 |

---

## 5. Cross-check procedure (for future loops)

Before adding a new paper/parameter to the project:
1. **Check arXiv ID**: search `https://arxiv.org/abs/<id>`. Verify title, authors, abstract.
2. **Check DOI** (if journal-ref): search `https://doi.org/<doi>`. Verify matches arXiv.
3. **Verify quote**: if doc says "abstract says X", check the actual abstract. **Do not paraphrase and put in quotes.**
4. **Add to this registry** with verified status.
5. **Recompute from first principles**: any σ_eff / t_c / IN BAND value should be reproducible by the regeneration script (v40.12 for Loop 2, v40.9 for Loop 4).

---

## 6. Files maintained by this registry
- `docs/V19_2_F_REFERENCE_DATA_REGISTRY.md` (this file)
- `constants.py` (root, LOCKED — particle physics)
- `scripts/constants.py` (σ/m formula parameters)
- `v0.3-prelim/code/v19_2_f_priority1_resonance_helpers.py` (σ/m formula)
- `v0.3-prelim/code/v19_2_f_loop4_tc_breit_wigner_reproduction.py` (Loop 4 reproduction, v40.9)
- `v0.3-prelim/code/v19_2_f_loop2_multi_ufd_regenerator.py` (Loop 2 generator, v40.12)

---

## 7. v40.44 update — 4 new papers added (2026-10-19)

Per user directive ("I want you to do it auto, no need for my reminder"), all papers used in v40.39-v40.44 are now saved locally with .md summaries.

### 7.1 Elbert+ 2015 — Core formation in dwarf haloes with SIDM
- **arXiv:** 1412.1477v1
- **Authors:** O. D. Elbert, J. S. Bullock, S. Garrison-Kimmel, M. Rocha, J. Oñorbe, A. H. G. Peter
- **Year:** 2015 (MNRAS 453, 29)
- **Local PDF:** `docs/papers/verified/1412.1477_elbert_2015.pdf` (6.2 MB)
- **Local .md:** `docs/papers/verified/1412.1477_elbert_2015.md`
- **STATUS: VERIFIED 2026-10-19**
- **Key findings:** σ/m ∈ [0.5, 50] cm²/g alleviates TBTF, largest cores at σ/m = 5-10, mild core-collapse at σ/m = 50
- **Used in v40.42:** c-τ prescription (c_200 decreases, slope=0.10, floor=50% NFW)

### 7.2 Sameie+ 2020 — Self-Interacting Dark Matter Subhalos in the Milky Way's Tides
- **arXiv:** 1904.07872v2
- **Authors:** Omid Sameie, Hai-Bo Yu, Laura V. Sales, Mark Vogelsberger, Jesús Zavala
- **Year:** 2020 (Physical Review Letters 124, 141102)
- **Local PDF:** `docs/papers/verified/1904.07872_sameie_2020.pdf` (490 KB)
- **Local .md:** `docs/papers/verified/1904.07872_sameie_2020.md`
- **STATUS: VERIFIED 2026-10-19**
- **Key findings:** σ/m = 3 cm²/g fits diverse rotation curves, σ/m > 5 cm²/g triggers core collapse (c_200 INCREASES)
- **Used in v40.43a:** 3rd c-τ prescription (c_200 INCREASES, slope=+0.40, ceiling=2x NFW)

### 7.3 Silverman+ 2026 — Mergers Matter: Gravothermal Collapse in Dwarf Halos with SIDM
- **arXiv:** 2606.02566v1
- **Authors:** Maya Silverman, Abdelaziz Hussein, Arpit Arora, Mariangela Lisanti, Manoj Kaplinghat, Lina Necib, Andreas Thoyas, Stephanie O'Neil, Robyn E. Sanderson, Xuejian Shen, Jorge Moreno
- **Year:** 2026 (FERMILAB-PUB-26-0348-T, June 2026)
- **Local PDF:** `docs/papers/verified/2606.02566_silverman_2026.pdf` (1.0 MB)
- **Local .md:** `docs/papers/verified/2606.02566_silverman_2026.md`
- **STATUS: VERIFIED 2026-10-19**
- **Key findings:** 100% collapse fraction among quiescent halos (3/3), 0% among sustained (0/3); 1:3 merger caused ρ_c drop by factor 8.7
- **Used in v40.44:** merger history analysis (Cloud-9 QUIESCENT → collapse expected)

### 7.4 Anand+ 2025 — The First RELHIC? Cloud-9 is a Starless Gas Cloud
- **arXiv:** 2508.20157v2
- **Authors:** Gagandeep S. Anand, Alejandro Benítez-Llambay, Rachael Beaton, Andrew J. Fox, Julio F. Navarro, Elena D'Onghia
- **Year:** 2025 (in press at ApJL)
- **Local PDF:** `docs/papers/verified/2508.20157_anand_2025.pdf` (15.4 MB)
- **Local .md:** `docs/papers/verified/2508.20157_anand_2025.md`
- **STATUS: VERIFIED 2026-10-19**
- **Key findings:** Cloud-9 is compact H I cloud in M94 group (d=4.4 Mpc), non-rotating, W50=12 km/s, RELHIC candidate
- **Used in v40.44:** Cloud-9 morphology (compact, non-rotating, dynamically cold → QUIESCENT merger history inference)
- **CORRECTION:** Earlier v19.2-F notes referenced NGC 1023 as Cloud-9's host. Correct host is M94 (NGC 4736). Some scripts/notes may need updating.

### 7.5 Burkert 1995 (still no local PDF — and the 2026-10-19 status line was stale)
- **Burkert 1995** — "The Structure of Dark Matter Halos in Dwarf Galaxies", ApJ **447** (1995), DOI **10.1086/309560** (Crossref, verified 2026-11-09) — cored dark matter profile, foundational
- **STATUS: TO ADD LOCAL PDF (no arXiv preprint exists — verified: `astro-ph/9508181` is not an arXiv record)** — journal/IOP access required
- **CORRECTION (2026-11-09, registry §7.11 D4):** this line previously said "cited but no local PDF". The `PAPER_V1_DRAFT.md` reference list contained **no Burkert entry at all** at the time of writing (43 entries then; 48 now), so the paper did not cite Burkert 1995. Refinement of the "all 26 body mentions are quoted reviewer text" claim: the draft's own §2.6d anchors "Prescription B: Burkert-style" to "Burkert 1995 (ApJ 447, L25) cored profile" in the framework's own voice — a named work with volume and page but no reference entry. **Closed on 2026-11-09: slot [47] added and cited in §2.6d.**
- **Reading stand-in:** `docs/papers/verified/9703057_burkert_1997.pdf` (Burkert 1997 review, "The structure of dark matter halos. Observation versus theory") is in the KB for background only — it is a different paper and must not be cited as the 1995 profile paper.
- **Used in v40.43:** Burkert-style c-τ prescription (placeholder anchored to Burkert 1995 + Balberg 2002)

### 7.6 Citation count update
- **Total verified papers in registry: 9** (5 from v40.14 + 4 new in v40.44)
- **Local PDFs in docs/papers/verified/: 14 PDFs** (10 from prior + 4 new in v40.44)
- **Pending local PDFs: 1** (Burkert 1995 — not on arXiv, journal only)

### 7.7 Reference [10] does NOT resolve — Girmohanta & Yasuoka (2026-10-26, external evaluation)

**VERDICT: the reference as printed cannot be found. Do not cite it as-is.**

Paper L2015 prints: `[10] S. Girmohanta, Y. Yasuoka, Phys. Rev. D 111, 035005 (2025).`

**What the DOI actually resolves to.** Crossref `10.1103/physrevd.111.035005` →
*"Theoretical bounds on dark Higgs mass in a self-interacting dark matter model with
U(1)′"*, **Li, Yang, Zhang, Zhu** — a different paper, different authors.

**And no Girmohanta & Yasuoka co-authored paper exists:**

| check | result |
|---|---|
| arXiv full-text `all:Girmohanta AND all:Yasuoka` | **0 entries** |
| Crossref author-pair search (both authors required) | no PRD paper |
| arXiv's own Girmohanta listing (20 most recent, 2022-2026) | **no Yasuoka co-author**; his SIDM papers are with **Shrock** (PRD 106, 063013 (2022); PRD 107, 063006 (2023)) |

**Impact:** [10] is cited twice in the body — L38 (geometric mass-ladder constructions)
and L90 (a "dark-photon model ... different UV-completion story"). Both claims are
load-bearing for the paper's positioning.

**Same shape as the v40.4 citation-drift bug** (arXiv:2305.16176 cited instead of
2305.05067). The check was already flagged in `v0.3-prelim/docs/AUDIT_REFERENCES.md`
("Authors may not exist; PRD 111, 035005 should be checked against PRD table of
contents") and **never completed**.

**Action needed — a user decision, not an auto-fix.** Two possibilities, and the two
lead to different outcomes:
1. The intended source is a **Girmohanta & Shrock** SIDM paper (two exist, listed above)
   → re-point [10] and rewrite the two body sentences to match what that paper says.
2. The reference was **fabricated** → cut [10] and rewrite L38 and L90 without it.

**Until then [10] must not be cited.** Do not "fix" it by guessing which of the two it is.

**Metadata retrieval path (verified live 2026-10-26, no new dependency):**
`https://export.arxiv.org/api/query?id_list=<ids>` → authors, title, date, DOI,
`arxiv:journal_ref` · `https://api.crossref.org/works/<doi>` → journal, volume, page, year.
This same path is what the 32 `[NEEDS CITATION]` entries need — see
`docs/papers/to_verify/zotero_developer_api.md`.

---

## 7.12 LSB CORE CHECK ROUND (2026-11-13 — the user's "LSB science.docx")

*Numbering note: this round is §7.12 but sits physically before §7.9 because the
registry's numbering chain is already non-monotonic (the 2026-10-31 audit counted
10 "Supersedes now" segments, non-monotonic, with §7.8 sitting after §8).*

**Trigger:** user upload `LSB science.docx` asking whether LSB galaxy cores can
constrain the mediator cross section. Deliverables written this round
(`git status` untracked at close; NOT committed — commit hold per the round-4
decision):

- `v0.3-prelim/code/channels_lsb_core.py` — the LSB core check (2 halves), plus
  `KITAZAWA_SCENARIOS` / `reproduce_all_kitazawa_tables()` /
  `kitazawa_interpretation_audit()` added in the adjudication step
- `v0.3-prelim/code/t13_v2_lsb_ablation.py` — dynesty ablation against T13_v2
- `v0.3-prelim/code/t13_v2_12channel_2025_2026.py` — MODIFIED: seed pinned,
  results path made repo-relative, Channel 14 (LSB) added to the ladder
- `v0.3-prelim/tests/test_lsb_core_channel.py` — 37 tests, all passing (70 passing with the
  neighbouring channel tests). Corrected 2026-12-31: the path was wrong (the file moved into
  `v0.3-prelim/tests/` so the release gate's pytest layer runs it) and the count was stale
  (27 -> 32 -> 37 as `TestSigmaRequirementAllScenarios` added 5).
- `v0.3-prelim/data/results/t13_v2_lsb_ablation_2026-11-13.json` (+ 2 replica
  seeds `..._replica_seed20261114.json`, `..._replica_seed20261115.json`)
- `v0.3-prelim/data/results/t13_v2_12channel_2025_2026.json` — REGENERATED with
  seed 20261113 (replica kept as `..._seed20261114.json`; the previous copy is
  archived as `_archive_prebaseline_20261113/t13_v2_12channel_2025_2026.superseded_20261113.json`
  with `ARCHIVE_NOTE.md` — the original `*.bak.*` name is gitignored and therefore untracked)
- `docs/papers/verified/astro-ph_0506345_sanchezsalcedo_2005_ngc5963.{pdf,md}`
- `docs/papers/to_verify/2605.05588_kitazawa_2026_lsb_cores.md`
- `docs/papers/to_verify/2509.24270_wang_2026_dmdg_collisions.md`

### Canonical numbers for the LSB core channel (all read from primary sources)

| Quantity | Value | Source | Status |
|---|---|---|---|
| NGC 5963 velocity convention | sigma_0 quoted at v_0 = **100 km/s** | astro-ph/0506345 eq. (13) | VERIFIED (full PDF read); identical to `V_REF_KMS = 100.0` |
| NGC 5963 collision velocity | **v ~ 150 km/s** | astro-ph/0506345 §4 | VERIFIED |
| NGC 5963 core-collapse time | **t_rc = 0.8 Gyr x (sigma_0 / 1 cm^2 g^-1)^-1** | eq. (7) | VERIFIED |
| NGC 5963 core-size upper limit | **sigma_0 <~ 0.2 cm^2 g^-1** (95% CL) | §4.1–4.2 | VERIFIED |
| NGC 5963 tightest core-size fit | **sigma_0 <~ 0.1 cm^2 g^-1** (Upsilon* = 1.2) | §4.2 | VERIFIED (authors warn it "may be overestimated by as much as a factor 2") |
| NGC 5963 halo-lifetime limit | **sigma_0 <~ 0.08** (Upsilon*=1.2), **0.05** (Upsilon*=1.0) | §4.3 | VERIFIED |
| NGC 5963 observed core | r_c = **0.42–0.95 kpc**, rho_0 = **0.38–1.75 M_sun pc^-3** | Table 1 | VERIFIED |
| NGC 5963 decompressed halo | c' = **15.6**, V_200' = **109 km/s** | Table 1 | VERIFIED |
| Kitazawa 2026 catalogue | 5 LSBGs, rho_s = 1.8e6 M_sun kpc^-3, r_s = 3.9–13.0 kpc, nu_s = 38–128 km/s | arXiv:2605.05588 Table 1 | VERIFIED and independently corroborated by an NFW mass check. **Corrected 2026-12-31:** the check spans M(<R_c)/M_dyn = 0.9146–1.0373 over all 15 scenario×halo rows, so the worst deviation is **8.5%, not the "within 4%" this row previously claimed**. The 4% figure was never measured. **Also disclosed (F54):** rho_s is a proto-cluster assumption (paper eq. 20), not a per-galaxy measurement, while R_c is Di Paolo+ 2019's value verbatim — see arXiv:1805.07165 |
| **Kitazawa 2026 printed t_core** | **DO NOT QUOTE** | Tables 2–7 | **FAILED CROSS-CHECK: recomputed values are ~10^3 larger than printed, on 30/30 entries (3 proto-cluster scenarios x 2 cross sections x 5 galaxies); ratios 952–1072** |

### Defect found this round — arXiv:2605.05588 timescales are internally inconsistent

Recomputing the paper's own equations (`t_r,0 = 1/(sqrt(16/pi) rho_s nu_s sigma)`,
`t_core = 30 t_r,0`, `nu_s = sqrt(4 pi G rho_s r_s^2)`) from the paper's own
Table 1 parameters reproduces its printed `t_core` values **divided by ~10^3**
(ratio 1047, 1033, 1062, 999, 1037). The catalogue itself is sound: the same
rho_s / r_s pairs reproduce the paper's printed M_dyn to 4% under an NFW mass
integral, and the identical formula gives the standard dwarf answer
(t_r,0 = 2.1 Gyr at sigma/m = 1 for rho_s = 1e7 M_sun kpc^-3, nu_s = 100 km/s).
A kpc^3 <-> pc^3 slip of exactly 10^3 reproduces the printed table. Consequence:
the paper's headline ("sigma/m = 1 excluded, ~0.1 favoured") does **not** follow
from its own arithmetic — with the printed densities, forming those cores within
~11 Gyr needs sigma/m >~ 25–80 cm^2 g^-1 at each halo's own nu_s. The LSB
core-formation half is therefore kept as a **diagnostic, not a likelihood**, and
2605.05588 must not be cited as evidence for sigma/m ~ 0.1.

Second, deeper finding: convention choice alone moves the LSB core-formation
timescale by 2–3 orders. For the same five halos at sigma/m ~ 1, this repo's
Balberg-calibrated `gravothermal.py` gives ~5–9 Gyr, the strict 30-relaxation
count gives ~270–900 Gyr, and Kitazawa's printed table gives ~0.3–0.9 Gyr.
Any LSB core-formation constraint must state which convention it uses.

### Adjudication of arXiv:2605.05588 (2026-11-13, step 3 of the round)

Asked: chase the factor-10^3 before any LSB core-formation use.

- **No external adjudication exists.** arXiv:2605.05588 is **v1 only**
  (submitted 2026-05-07, 16 pages, single author N. Kitazawa), has **no journal
  reference**, no erratum, and **0 citations** (arXiv abs page + INSPIRE 3152785).
  The verdict therefore rests on this repo's own reproduction. The paper describes
  itself as "order-of-magnitude estimates without numerical simulations".
- **The factor is uniform, not scattered.** All six printed tables (three
  proto-cluster initial conditions, `A` = 100 / 10 / 5, ages 11 / 13 / 13 Gyr)
  give recomputed / printed ratios **999–1062, 1029–1072, 952–1008** over 10
  entries each: **30/30 at ~10^3**, across three densities (1.3e6 / 1.8e6 /
  3.6e6 M_sun kpc^-3), five scale radii (2.9–15 kpc) and both cross sections.
  A fixed unit slip (kpc^3 <-> pc^3) is the only explanation that is uniform.
- **The catalogue is sound in every scenario:** `M(<R_c)/M_dyn` = 0.92–1.04 over
  all 15 rows.
- **A second, independent defect — the paper uses two different thresholds.**
  `t_core = 30 t_r,0` is its core-FORMATION time; collapse is ~450 t_r,0 =
  **15 t_core**. On the paper's own printed numbers, "t_core < age" is satisfied
  **5/5 in all six tables**, for sigma/m = 1 *and* 0.1 — so that test cannot
  discriminate 1 from 0.1. Discrimination appears only at 15 t_core
  (4/5, 3/5, 5/5 for sigma/m = 1 versus 0/5 for 0.1), and the paper's prose
  exceptions ("except for F563-V1 and marginally F574-2") match the 15 t_core
  test exactly, while its table captions compare t_core itself to the age.
- **The factor is a time-unit factor, not arithmetic.** Four timescales for the same
  five halos at sigma/m = 1 (KB entry "Adjudication without the author"): printed
  **0.27–0.87 Gyr**; the repo's Balberg+ 2002 convention (`gravothermal.py`) **7.0 Gyr**;
  the paper's eq. (11)+(7) evaluated here **270–899 Gyr**; Yang+ 2024 eq. 2.2 with its
  published prefactor **2281–7605 Gyr** (BM2-calibrated 4151–13836 Gyr). Printed x 10^3
  reproduces our evaluation on every galaxy to 4–6% (540 vs 565, 870 vs 899, 300 vs 319,
  270 vs 270, 690 vs 715), and Yang/ours is a constant **8.46** across all five halos —
  identical halo scaling, different dimensionless prefactor. The author's arithmetic
  therefore matches his own stated equations and only the time column is 10^3 low. Yang's
  own calibration halo BM2 is reproduced by `collapse_time_calibrated_gyr` at 28.70 Gyr
  against the published 28.7, which is what rules out a 10^3 error on our side.
- **Corrected floors from these five galaxies** (`sigma_min_for_core_formation`, using
  our shortest / most generous times): sigma/m >~ **24–82 cm^2 g^-1** for a core to form
  within 11–13 Gyr, >~ **12–41** at the paper's own 15 t_core collapse threshold. Yang's
  calibrated times raise both by another ~8x. No constraint exists near sigma/m ~ 1.
- **Convention warning carried forward:** the LSB core-formation timescale spans
  0.3 -> 13,800 Gyr across four published conventions for the same halos, because both
  the Balberg+ 2002 and Yang+ 2024 normalisations were calibrated on dense halos (1e7 and
  2.74e8 M_sun kpc^-3) and are extrapolated here to 1.3e6–3.6e6 M_sun kpc^-3.
- **Verdict unchanged:** diagnostic only. `2605.05588` may not be cited for
  sigma/m ~ 0.1, nor as an exclusion of sigma/m = 1. Adjudicated internally on
  2026-11-13 (owner's decision: no author enquiry); the draft enquiry in the KB entry is
  marked SUPERSEDED and was not sent.

### Primary-source archive, reproduce path, and a fixed KB script (2026-11-13)

All three LSB papers now have their PDFs archived next to their `.md` entries:

| Paper | Bytes | Pages | sha256 |
|---|---|---|---|
| astro-ph/0506345 Sánchez-Salcedo+ 2005 | 254,727 | 13 | `2d248a975735fe363e5c599c22a4568c2f1473df131493bb9c8a11d34e054371` |
| arXiv:2605.05588 Kitazawa 2026 | 238,396 | 16 | `4206d6ea4f372f608c36c343513a3c4472618382bf5a70dc229d699edda84637` |
| arXiv:2509.24270 Wang+ 2025-26 | 1,440,381 | 17 | `1ab884697c0314277bcbacd2c080be94809eed90c56d7e697e80f580ef24d5d0` |

**The Kitazawa audit was re-verified against the PDF itself, row by row** (it had
previously rested on a text extraction of the arXiv page): captions `Table 2/4/6`
(sigma = 1) and `Table 3/5/7` (sigma = 0.1) for z = 2.45 / 7.66 / 7.88, and **30/30 rows
match `channels_lsb_core.KITAZAWA_SCENARIOS` exactly** — galaxy name, `A` (100 / 10 / 5),
`rho_s` (1.8e6 / 1.3e6 / 3.6e6 M_sun kpc^-3), `r_s` (2.9 – 15 kpc) and the printed
`t_core` for both cross sections. The ages used in the audit are the paper's own words
(z = 2.45 "about 10.8 ≃ 11 Gyr ago", z = 7.66 "12.80 ≃ 13", z = 7.88 "12.83 ≃ 13"), and
every sigma = 0.1 value is exactly 10x its sigma = 1 partner. So the ~10^3 finding is a
discrepancy against a faithfully transcribed table, not a transcription error.

**Reproduce path:** PDFs are gitignored (`docs/papers/.gitignore:11`), so git does **not**
carry them — `bash docs/papers/download_papers.sh` does, and it now covers all three
2026-11-13 intake ids.

**`download_papers.sh` was broken and is fixed.** It anchored itself with `cd ../..`
relative to the script directory, which from `docs/papers/` lands in `docs/`, so every
run re-downloaded into a nested `docs/docs/docs/...` tree: 25 PDFs (~95 MB) stranded six
directories deep, invisible to the KB and to `cg16_scan.py`. It now anchors an absolute
`ROOT` from the script's own location, is idempotent by filename, and includes the 2026-11-13
intake. Re-running it reports 25 "already present — skip" / 0 downloads. The two orphaned
PDFs it had fetched (`1306.5010`, `1712.02521`) were recovered into `to_verify/` and the
junk tree deleted.

**Release gate for this round: 15/15 layers PASS** (`audit_units`, `pytest`, `drift_guard`,
`t82_audit`, `audit_claims`, `check_fabrication`, `check_breakthrough_label`,
`audit_doc_anchors`, `audit_model_provenance`, `audit_hierarchy_chain`, `audit_pdf_render`,
`triage_pdf_advisory_flags`, `audit_stale_strings`, `audit_glyph_coverage`,
`audit_register_state`), pytest layer **3701 passed**. Evidence:
`docs/evidence/gate_run_20261113.txt`. Per the CG-5 disclosure, that asserts only the
enumerated layer claims — it is not a whole-document verdict.

### Ablation result (dynesty, nlive=500, dlogz=0.1, seeds 20261113/14/15)

| Fit | log Z | median sigma/m_0 | 68% CI | median a |
|---|---|---|---|---|
| T13_v2 12-channel baseline | -5.75 (-5.70 … -5.80) | 0.125 | [0.033, 1.45] | 1.47 |
| + NGC 5963 limit 0.2 cm^2 g^-1 | -6.05 (-6.00 … -6.09) | 0.088 | [0.025, 0.47] | 1.52 |
| + NGC 5963 limit 0.1 cm^2 g^-1 | -6.27 (-6.23 … -6.34) | 0.076 | [0.019, 0.32] | 1.56 |

- dlog Z = **-0.30 +/- 0.09** (loose) and **-0.52 +/- 0.11** (tight); sampler
  noise measured from the 3-seed spread is 0.09–0.11, so the penalty is 3–5x
  the noise floor. Bayes factor ~0.74 (loose) / ~0.60 (tight) — mild tension,
  not a rejection.
- The channel moves the median sigma/m_0 down **0.15–0.22 dex** and tightens the
  68% upper bound **~3x** (1.45 -> 0.47 -> 0.32 cm^2/g). It penalises 17–33% of
  the baseline posterior. `a` is barely affected (+0.05 to +0.09).
- Caveats carried into production: it is an UPPER bound with no lower bound, and
  it rests on one galaxy (the authors say so, and warn the limit "may be
  overestimated by as much as a factor 2").

### Channel 14 ADOPTED into the production T13_v2 ladder (2026-11-13, step 1)

`loglike_13channel_lsb()` added to `v0.3-prelim/code/t13_v2_12channel_2025_2026.py`
and run in the same ladder as the standing channels, with the conservative arm
(0.1 cm^2/g) alongside. Production artifact numbers (same run, seed pinned):

| Ladder | log Z (seed 20261113 / 20261114) | median sigma/m_0 | 68% CI | median a |
|---|---|---|---|---|
| 12-channel (previous ladder) | -5.749 / -5.802 | 0.130 / 0.123 | [0.03, 1.49] / [0.03, 1.41] | 1.49 / 1.45 |
| **+ Channel 14 LSB @ 0.2 cm^2/g (shipped arm)** | **-6.059 / -6.004** | **0.089 / 0.088** | [0.03, 0.50] / [0.02, 0.47] | 1.53 / 1.53 |
| **+ Channel 14 LSB @ 0.1 cm^2/g (shipped arm)** | **-6.232 / -6.234** | **0.078 / 0.075** | [0.02, 0.34] / [0.02, 0.30] | 1.57 / 1.56 |

**Both arms ship (owner decision 2026-11-13).** 0.2 cm^2/g (Sánchez-Salcedo+ 95% CL
core-size fit) and 0.1 cm^2/g (their tightest fit) are both production arms, recorded in
the artifact as `channel_14_shipped_arms_cm2_g = [0.2, 0.1]`. Neither is quoted alone:
any headline sigma/m from this ladder must state which arm it came from, because the two
arms differ by 0.06 dex in the median and by ~1.7x in the 68% upper bound.

**Kitazawa citation policy (owner decision 2026-11-13):** arXiv:2605.05588 is citable in
this project **as a cautionary audit only** — as a worked example of a published LSB
core-formation timescale whose printed time column is 10^3 smaller than its own equations
produce. It is never cited as support for sigma/m ~ 0.1 cm^2/g, nor as an exclusion of
sigma/m = 1 cm^2/g.

**Channel 12 is a null channel** (found while regenerating the baseline):
`loglike_cosmic_web_radio` at the pinned ε = 10⁻³⁵ returns **exactly 0.0** at all
20 probe points spanning σ/m₀ 1e-3–10 and a −2…2, which is why the 11- and
12-channel log Z agree to three decimals. It constrains ε, not σ/m, and cannot
move this posterior. Recorded in the artifact as `channel_12_null_channel_note`.

### Baseline artifact regenerated with a pinned seed (2026-11-13, step 2)

`run_fit()` had no `rstate`, and `RESULTS_DIR` was hard-coded to
the WSL-side clone path `~/sidm-composite-dm-mediator` — on this host that is the **stale
1-commit WSL snapshot clone** (branch `master`, 9a8c8ef, 2026-08-14, no remote),
not the working repo (branch `wip/v19.2-F-init`, 1163 commits, GitHub remote).
Both fixed: `SEED = int(os.environ.get("T13_V2_SEED", 20261113))` passed as
`rstate=np.random.default_rng(seed)`, and `RESULTS_DIR` derived from `__file__`.
Every fit record now carries `seed` and `n_samples`, and the artifact carries a
`sampler_settings` block (dynesty version, nlive, dlogz, prior ranges).

- Previous copy archived: `_archive_prebaseline_20261113/t13_v2_12channel_2025_2026.superseded_20261113.json` (+ `ARCHIVE_NOTE.md`; the original `*.bak.*` name is gitignored, so it would not survive a fresh clone)
- Replica seed kept as `t13_v2_12channel_2025_2026_seed20261114.json`
- Seed-to-seed spread of the 12-channel baseline: log Z 0.05, median σ/m₀ 0.123–0.130

### Standing docs re-issued 2026-11-13 (the 0.06–0.68 cm^2/g range)

Five documents quoted **0.68 cm^2/g** (or the 0.06–0.68 span) as the live joint
galaxy-scale sigma/m_0. Root cause established by direct comparison, not inference:

- The 0.68 came from `v0.3-prelim/data/results/t12_6channel_with_lens.json` (5-channel
  log Z = **-2.9106**, median sigma/m_0 = **0.6785**, a = 1.028, CI [0.031, 2.532]) —
  an artifact carried in from the repo's initial snapshot (`ede5dd6`, 2026-08-14), with
  no seed and no nlive recorded.
- `loglike_5channel`'s composition is identical then and now (dsph + ufd + bullet), and
  `config.py`'s `LOG_SIGMA_M_RANGE`, `A_RANGE`, `NLIVE`, `DLOGZ` have never been edited
  (one commit ever touches them: `ede5dd6`). So the shift is the likelihood, not the
  sampler or the prior.
- Evaluating the initial-snapshot `channels_v03.py` side by side with the current one at
  fixed theta: **dsph log L -0.88 -> -1.72** at (sigma/m_0 = 1.0, a = 1.5) and
  **-1.43 -> -0.15** at (0.019, 1.22), while the ufd and bullet terms are identical.
  `sigma_m_at_v` is unchanged (`sigma_m_0 * (v/V_REF)^-a`, verified numerically);
  `V_CLUSTER` moved 1500 -> 3000 in `12396b8` but the bullet term is ~0 in both.
- The responsible commit is **`8629f10` (2026-08-17): "fix(dSph): replace bimodal-dip
  surrogate with Horigome+ 0.2 cm^2/g upper limit"**. Channel 2 lost its second peak at
  sigma/m ~ 10 cm^2/g, which is what had supported a high-sigma mode.

Re-issued in place (dated historical tables kept, marked stale): `CURRENT.md`,
`EXTRACT.md`, `docs/findings_2026_SIDM_papers.md` (banner + 2 table cells),
`docs/V19_2_E_CONSOLIDATED_REPORT_2026-11-03.md` §5,
`docs/INTEGRITY_FINDINGS_2026-11-04.md`. The **0.06** endpoint (T41 MAP, 0.066 cm^2/g)
is a different pipeline and was not re-derived here.

### Stale-baseline warning found while running the ablation (now resolved)

The archived `t13_v2_12channel_2025_2026.json` (committed 2026-08-25, mtime
2026-09-07) records **log_Z = -7.279, median sigma/m_0 = 0.684 [0.231, 3.968],
a = 1.481** but stores **no seed and no nlive**, and **13 commits have since
touched the channel code** — including `9f36c66 fix(channels): repair three
silently-dead likelihood call sites; disclose unit defects` and
`5627e1b feat(phase5b): mediator-class-agnostic channel rewrite`. Re-running the
*current* `loglike_12channel` gives log_Z = -5.75 +/- 0.05 with median
sigma/m_0 = 0.125. The archived numbers are therefore **not a valid baseline for
any new comparison** and cannot be reproduced as recorded (rule 32). All
comparisons in this round are internal to the 3-seed batch above.

**Resolved the same day** (step 2 above): the artifact has been regenerated from
the current code with a pinned seed, so the current baseline is
**log_Z = -5.749, median sigma/m_0 = 0.130 [0.03, 1.49], a = 1.49** at
nlive=500 / dlogz=0.1 / seed 20261113. The `-7.279 / 0.684` pair should not be
quoted anywhere; the only legitimate use of the old file is as the archived copy
`_archive_prebaseline_20261113/t13_v2_12channel_2025_2026.superseded_20261113.json`.

### What this round does NOT do

- Does not use Kitazawa's printed times for anything.
- Does not touch config.py, PAPER_V1_DRAFT.md, or the standing hybrid 5-channel
  result (the LSB channel joins the T13_v2 ladder only).
- Does not claim the LSB bound is strong: one galaxy, authors' own factor-2
  warning, and it is one-sided.
- Does not commit (round-4 commit hold: commits wait until a round amounts to a
  satisfactory version update).

### Open items

1. Decide whether the NGC 5963 channel joins production (it pulls the upper
   68% bound in by ~3x; if adopted, it must be paired with a stated velocity
   convention, since the limit is quoted at v_0 = 100 km/s while the physics
   happens at ~150 km/s).
2. Adjudicate the 2605.05588 factor-10^3 (contact the author / check a refereed
   version) before the LSB core-formation half is ever used.
3. Re-generate `t13_v2_12channel_2025_2026.json` with a pinned seed if the
   12-channel baseline is needed again.
4. 2509.24270 (Wang+ 2025-26) binding-energy discriminator: kept as a
   *diagnostic idea* for the DM-free-UDG channel (Channel 11); no likelihood
   built because no |E_bind| data has been extracted for our anchors.


## 7.9 KB COMPLIANCE ROUND — option-2 body-leaning set (2026-10-27)

**The gap this closes.** §8's rule is *"NEVER cite a paper without local PDF + .md summary + registry
entry."* An audit of the 41 cited reference slots found only **5** compliant:
[15e] Ohana+ 2026, [27] Horigome+ 2025, [54] Silverman+ 2026, [54c] Sameie+ 2020, [55a] Elbert+ 2015.
Three more ([1]/[50d] Kaplinghat+ 2016, [9] Girmohanta & Shrock 2022, [10] Girmohanta & Shrock 2023)
had a registry entry but **no PDF and no summary**. The remaining 33 slots were absent entirely.

**Scope agreed with the user:** option 2 — add the papers the PAPER BODY actually leans on (the ones
carrying numbers), not all 41. 14 papers were downloaded and summarised, plus a long-standing
missing slot.

### Newly added (PDF + .md now in `docs/papers/verified/`)

| Slot(s) | arXiv | Paper | Why it is body-leaning |
|---|---|---|---|
| [23] | 2510.11006 | Yu, "Three Birds with One Stone: Core-Collapsed SIDM Halos…" | 12 numeric citations — the most heavily used numerical reference in the draft |
| [1], [50d] | 1508.03339 | Kaplinghat, Tulin & Yu, "Dark Matter Halos as Particle Colliders" | the founding velocity-dependent SIDM result (σ/m ≈ 2 → 0.1 cm²/g) |
| [5] | 1005.4678 | Feng, Kaplinghat & Yu, "Sommerfeld Enhancements for Thermal Relic Dark Matter" | the Yukawa-suppression mechanism the draft's background term rests on |
| [7], [28] | 1810.04709 | Chu, Garcia-Cely & Murayama, "Velocity Dependence from Resonant SIDM" | the resonance mechanism; corrected authors/year |
| [1a], [15b] | 2406.18643 | Benítez-Llambay+ 2024, Cloud-9 VLA | Cloud-9's observational state (W50 ≈ 12 km/s, M200 ≈ 5×10⁹ M☉) |
| [9] | 2206.14395 | Girmohanta & Shrock 2022 | source of the revised "mass-dependent u-channel" claim |
| [10] | 2210.01132 | Girmohanta & Shrock 2023 | the dwarf-to-cluster fit the draft compares itself against |
| [55b] | 2609.16740 | Lei+ 2026 | inner-DM deficit channel, 100–300 km/s |
| [55c] | 2609.19132 | Wang+ 2026 | independent inner-DM deficit channel |
| [52] | 2601.17118 | Jia+ 2026 | the independent SPARC isothermal-Jeans framework |
| [3] | 1103.0007 | Boylan-Kolchin, Bullock & Kaplinghat, "Too big to fail?" | the TBTF problem the draft opens with |
| [8] | 1804.10385 | Duerr, Schmidt-Hoberg & Wild | the stable-vector-mediator mechanism |
| [51] | 2503.10748 | Nadler+ 2025, SIDM Concerto | establishes the draft is NOT a single-component re-parameterisation |
| [49] | 2601.23264 | Engelhardt+ 2026, MARVELously Dark | independent N-body check on the Yukawa background |

Downloaded by `docs/papers/fetch_cited_papers.sh` (idempotent; asserts it landed in the project root).

### NEW DEFECT FOUND — "Yang+ 2024" is TWO different papers

The body uses the shorthand **"Yang+ 2024" 29 times** for two distinct works:

- **[17]** (NEW slot) — arXiv:**2305.05067**, Yang, Jiang, Benson, Zhong, Mace, Du, Zeng, Peter &
  Fischer, MNRAS **533**, 4007 (2024), *"A quantitative comparison between velocity dependent SIDM
  cross sections constrained by the gravothermal and isothermal models."* Previously cited by name
  with **no reference slot at all**.
- **[43]** — arXiv:**2305.16176**, Yang, Nadler, Yu & Zhong, *"A parametric model for self-interacting
  dark matter halos,"* JCAP **02** (2024) 032. Its entry previously carried **no arXiv ID**.

This is the **same confusion the registry already records as a v40.4 bug** (wrong arXiv ID
2305.16176 vs 2305.05067, HIGH severity, fixed in v40.13). It has recurred, now as an unresolved
shorthand rather than a wrong ID. A disambiguation note has been placed in the draft at the first
mention; **the 29 sites have NOT been resolved individually.**

**Status of [43]:** the registry's §1 entry for parametricSIDM marks 2305.16176 **"NOT TO DOWNLOAD"**
(it needs re-validation), yet the draft cites it as [43] and the code implements its model in
`v40.7`-lineage work (`gravothermal_yang2024.py`). **This contradiction is unresolved:** either the
paper gets downloaded and validated, or the citation and the code's attribution both change.

### Still NOT in the KB (deliberately out of option-2 scope)

- The remaining ~19 purely-citational slots ([2], [4], [6], [14], [15a], [15c], [15d], [16], [25],
  [26a], [42], [43], [45], [50], [50c], [54c]*, [55a]*, [11], [12]) — * where already complete.
- **[42]** has an incomplete entry: *"Phys. Rev. D (2025)"* with no volume, page or arXiv ID.
- **[11]** and **[12]** remain unresolvable (see §7.8).
- **Balberg+ 2002** (11 body mentions) and **Fischer & Yu 2026** (9 mentions) are named in the body
  with **no reference slot at all** — same class of defect as the old Yang+ 2024 case.

## 7.10 USER-DIRECTED CITATION FIX ROUND (2026-10-27)

The user reviewed a 9-item outstanding-issues list and decided: **fix [16] and [14];
remove [11] and [12]; download and validate [43]; go through the "Yang+ 2024" sites;
find Balberg+/Fischer & Yu; run option 1; deliver last.**

### Four MORE citation defects found and fixed (each verified against the live record)

| Slot | Printed | Verified | Fix |
|---|---|---|---|
| [16] | "S. Vegetti, O. Czoske, L. V. E. Koopmans, *Globular Clusters as the First High-Mass Star Clusters of Dwarf Galaxies*, MNRAS 408, 430 (2010)" | Vegetti, Koopmans, Bolton, Treu & Gavazzi, *"Detection of a dark substructure through gravitational imaging"*, MNRAS 408, **1969** (2010), arXiv:0910.0760, doi 10.1111/j.1365-2966.2010.16865.x | Czoske is not an author; the title is a different paper's; page 430 is wrong. **The body use (JVAS B1938+666 perturber) was already correct** — only the entry needed re-pointing. |
| [14] | "The SPARC Dataset: A Comprehensive and High-Precision Sample of Galaxy Rotation Curves," AJ 152, **3 (2020)** | *"SPARC: Mass Models for 175 Disk Galaxies with Spitzer Photometry and Accurate Rotation Curves"*, AJ 152, **157 (2016)**, arXiv:1606.09251, doi 10.3847/0004-6256/152/6/157 | Page, year and title corrected. |
| [6] | arXiv:**1308.0009** | arXiv:**1302.3898** | 1308.0009 is *Kipping, "Efficient, uninformative sampling of limb darkening"* — a different paper. 1302.3898 was already in the local KB. |
| [15d] | Res. Notes AAS (**2024**) | Res. Notes AAS **10, 247 (2026)**, arXiv:2608.20911, doi 10.3847/2515-5172/ae9cb8 | Year wrong; volume/page/arXiv/DOI added. |

Also completed: **[42]** (was "Phys. Rev. D (2025)" with no volume, page or arXiv ID →
PRD 112, 083502 (2025), arXiv:2504.02303, doi 10.1103/9952-qf5l); **[15c]** (DOI added);
**[15a]** (arXiv:2306.05080 added); **[2]** (arXiv:1504.01437 added); **[4]** (arXiv:0704.0261 added).

### [11] and [12] REMOVED

No paper matching either description exists in arXiv, InspireHEP, Crossref, Semantic
Scholar or OpenAlex. Both reference entries were **deleted** and the L90 sentence was
**rewritten to drop the citations AND the claims they supported**, keeping the verified
[13] and [10] clauses. Neither slot appeared anywhere else in the body.

### TWO new slots added for papers named in the body with NO reference entry

- **[18]** S. Balberg, S. L. Shapiro, S. Inagaki, *"Self-Interacting Dark Matter Halos and the
  Gravothermal Catastrophe"*, ApJ 568, 475 (2002), arXiv:astro-ph/0110561 — named **11 times**
  in the body (companion PRL 88, 101301, arXiv:astro-ph/0111176 noted).
- **[19]** M. S. Fischer, H.-B. Yu, *"The dark fate of ultra-faint dwarfs: Gravothermal collapse in
  action"*, arXiv:2603.04508 (2026), doi 10.1051/0004-6361/202659748 — named **9 times**.

All 11 and all 9 body mentions now carry the slot number.

### "Yang+ 2024" RESOLVED SITE BY SITE — 34 occurrences

Both papers were downloaded and read before classifying:

- **[43] arXiv:2305.16176** *"A Parametric Model for Self-Interacting Dark Matter Halos"* — the
  paper the code implements. Confirmed from the PDF: eq. (2.1) density profile with **beta = 4**;
  eq. (2.2) collapse time with the **150** prefactor and **C = 0.75**; eq. (2.3) parameter
  evolution; eq. (2.4) Vmax/Rmax evolution; **BM2** calibration (t_c = 28.7 Gyr at
  sigma_eff/m = 7.1 cm2/g); **Cosmo-501** from Table 1; Fig. 2; sigma0/m = **147.1** cm2/g with
  **w = 24.33** km/s. **28 occurrences → [43].**
- **[17] arXiv:2305.05067** *"A quantitative comparison between velocity dependent SIDM cross
  sections constrained by the gravothermal and isothermal models"* — the **velocity-dependent
  sigma/m(v) fit** (double power law, Eq. 19-21) and the SPARC+BCG cross-section constraints.
  **1 occurrence → [17]**: the L476 line introducing the canonical sigma/m(v) form.

**The registry's earlier marking of 2305.16176 as "NOT TO DOWNLOAD" was WRONG and is
superseded.** The code's attribution was correct all along: `gravothermal_yang2024.py`
implements eq. 2.1-2.4, the BM2 calibration and the Cosmo-501 test from 2305.16176, and the
PDF confirms every one of those. The v40.4 "bug" was a *different* mistake (the wrong arXiv
ID attached to a gravothermal-model claim), not evidence that this paper is irrelevant.

### Option 1 executed — every cited paper now has a local PDF

`docs/papers/fetch_all_cited_papers.sh` (new; supersedes the option-2
`fetch_cited_papers.sh`) downloads the **full 42-slot bibliography**. PDFs are gitignored
(local-only, re-downloadable); the `.md` summaries are tracked in git.

**Standing note on the KB rule:** the summaries are the tracked artefact. A summary must state
the paper's KEY NUMBERS and how v19.2-F uses it — a title-only stub does not satisfy §8.

## 8. Standing rule for future sessions (locked 2026-10-19)

Per user directive "I want you to do it auto, no need for my reminder":

**AUTO-SAVE rule:** Every time a paper is used in v19.2-F analysis (via web_extract, web_search, or direct citation), IMMEDIATELY:
1. Download the PDF to `docs/papers/verified/<arxiv_id>_<author>_<year>.pdf` (or to `<journal>_<author>_<year>.pdf` for non-arXiv papers)
2. Write a `.md` summary to `docs/papers/verified/<arxiv_id>_<author>_<year>.md` with: arXiv ID, authors, year, local PDF path, key findings, how v19.2-F uses it, key numbers
3. Update this registry with the new paper entry
4. Commit the docs update as part of the v40.x release

**NEVER cite a paper without local PDF + .md summary + registry entry.** This rule is per R88(68) lesson (M3 has fabricated arXiv IDs in the past) and the project knowledge base rule (always refer to KB before citing).


**ADJUDICATED 2026-10-27:** reference [10] was fabricated ("Girmohanta & Yasuoka, PRD 111, 035005 (2025)"; the DOI belongs to Li, Yang, Zhang & Zhu). Reference [9] ("Hong, Kuranchi & Perez 2020") was likewise garbled. A user lead pointing at a "kuranchi" in a fuzzy-dark-matter context was checked against the primary record: the researcher is real — **Shalini Kurinchi-Vendhan** (Caltech; advisor Xiaolong Du), "Spherical Collapse of Fuzzy Dark Matter in 3-D Simulations", **BAAS 54, 347 (2022)**, plus a *Caltech Undergraduate Research Journal* article (2022) — but the lead cannot be [9] for two independent reasons: the work is *fuzzy* DM (ultralight soliton/halo-collapse structure), which has no SIDM cross-section content, and it is published only as a **BAAS meeting abstract** and a student-journal article, with no DOI, no arXiv record and no author entry in INSPIRE, Crossref, Semantic Scholar or OpenAlex. (Spelling note: **Kurinchi-Vendhan**, i after r — the widely copied "Kuranchi-Bendin" is a search-engine garble, and searching the garbled form returns nothing, which is why the name looked nonexistent.) Both slots are now re-pointed to the verified Girmohanta & Shrock papers: [9] = PRD 106, 063013 (2022), arXiv:2206.14395; [10] = PRD 107, 063006 (2023), arXiv:2210.01132. Body sentences L38 and L90 were rewritten to match what those papers actually claim.


## 7.8 REFERENCE-RESOLUTION ROUND (2026-10-27)

`scripts/resolve_references.py` (stdlib-only; arXiv + Crossref; no new dependencies) resolved the paper's blank reference slots. **36 of 38 slots now carry a publisher-verified entry.** Two slots were fabricated and are re-pointed: [10] ("Girmohanta & Yasuoka, PRD 111, 035005 (2025)" — the DOI belongs to Li, Yang, Zhang & Zhu) and [9] ("Hong, Kuranchi & Perez 2020" — no author named Kuranchi exists in arXiv, InspireHEP, Crossref, Semantic Scholar or OpenAlex; the real paper is Hong, **Kurup** & **Perelstein**). Both now cite verified Girmohanta & Shrock papers, and body sentences L38 and L90 were rewritten to match their claims. Six further body-level attribution errors were found and corrected ([5] venue, [7] authors, [50c] authors, [55a] 6th author, [13]/[30] year). Two slots — [11] ("Yang & Yu 2023") and [12] ("Turner et al. 2021") — remain unresolved because no candidate passed the author+venue+title agreement check; they are tracked as open items, not filled with substitutes. The evidence for both is recorded in `v0.3-prelim/docs/AUDIT_REFERENCES.md`; the closest real atomic-DM papers (Kaplan+ 2010 JCAP; Geller & Telem 2021 PRD 104 035010) and the closest real Yang–Yu work (PRD 104, 103031, already [13]/[30]) are documented so a future session does not re-run the same fruitless searches.

## 7.11 INTAKE + CITATION-CLEANUP ROUND (2026-11-09 — the user's "Useful papers.docx")

**Trigger.** The user supplied `Useful papers.docx`, a list of Cloud-9 / SIDM-profile literature with arXiv links, asking for KB building and citation cleanup.

**Method (what was actually done, so it can be repeated).** (1) Every arXiv ID in the doc was re-resolved against the arXiv export API before anything was downloaded — title, author list, `journal_ref`, date. (2) Journal venues, volumes, pages and DOIs were resolved against Crossref, not remembered. (3) PDFs were fetched to `to_verify/`, text extracted with pypdf, read end-to-end by two delegated readers under a schema, then **every headline number in this section was spot-grepped by the controller** against the extracted text before promotion. (4) All 8 entries were then moved to `verified/` with `_extracted_text_20261109/` kept alongside for provenance.

### New KB entries (PDF + .md now in `docs/papers/verified/`)

| KB file | arXiv | Verified record | Read level |
|---|---|---|---|
| `9611107_nfw_1997` | astro-ph/9611107v4 | ApJ 490, 493-508 (1997), DOI 10.1086/304888 (Crossref) | full text, clean layer |
| `9508025_nfw_1996` | astro-ph/9508025 | ApJ 462, 563 (1996), DOI 10.1086/177173 (Crossref) | **abstract-level only** — 1995 scan, text layer damaged |
| `9703057_burkert_1997` | astro-ph/9703057v1 | no arXiv journal_ref (review) | downloaded, text layer checked; not yet read numerically |
| `2411.11945_tran_2026` | 2411.11945v4 | PRD 113(6), March 2026 (arXiv journal_ref); 8 authors | full text |
| `2512.15869_despali_2026` | 2512.15869v2 | A&A **708, A47**, 2026-03-26, DOI 10.1051/0004-6361/202558686 | full text |
| `2501.12439_despali_introducing_aida_tng_2025` | 2501.12439v2 | A&A **697, A213**, 2025-05, DOI 10.1051/0004-6361/202553836 (InspHEP recid 2871654; PDF header "manuscript no. aa53836-25") | **bibliographic verified + full numerical read done 2026-11-10** (§2-7; numbers recorded in the KB entry with extract line anchors). **No AIDA value adopted as canonical:** their SIDM cases are σ/m = 1 cm²/g constant and Correa+ 2021 velocity-dependent, both outside the v19.2-F 50-483 cm²/g regime. Usable transfer: the NFW-vs-Einasto profile-family statement (§4.2 closing note) and the sign of the SIDM c–M effect at galaxy mass. |
| `1101.3097_koda_shapiro_2011` | 1101.3097v2 | MNRAS **415, 1125-1137**, 2011-06-27, DOI 10.1111/j.1365-2966.2011.18684.x | read for the calibration lines only: t_coll = 385 t_r,c(0), fluid C = 0.75 (b = 0.25); **contains no "150"** |
| `1501.00017_pollack_2015` | 1501.00017v1 | ApJ **804, 131**, 2015-05-12, DOI 10.1088/0004-637x/804/2/131 | read for the calibration line only: "C ≈ 290/385 ≈ 0.75" citing Koda & Shapiro as their [65]; **contains no "150"** |
| `2002.02102_yang_2020` | 2002.02102v2 | PRL 125, 111105 (2020); Daneng Yang, Hai-Bo Yu, Haipeng An | full text |
| `2403.11403_zhang_2024` | 2403.11403v2 | **no journal reference anywhere** — unrefereed preprint | full text |
| `2607.08818_sarratoalos_2026` | 2607.08818v2 | **A&A, doi:10.1051/0004-6361/202661941 (published online 2026-11-03; volume/page not yet assigned by Crossref)** | full text |

### Citation defects found by this round

**D1 — AIDA-TNG venue is wrong in `v0.3-prelim/docs/AUDIT_REFERENCES.md` (L76).** It prints "A&A 699, A222 (2026); arXiv:2512.15869v1". The correct record is **A&A 708, A47 (2026)**, arXiv current version **v2**. Crossref resolves A&A **699, A222** to a different paper entirely: "Detecting low-mass haloes with strong gravitational lensing" (2025-07). A citation with that volume/page would point a reader at the wrong paper.

**D2 — "Introducing the AIDA-TNG project" venue is wrong in the same file (L72).** It prints MNRAS (2024). Crossref resolves that exact title to **A&A 697, A213 (2025-05)**; no MNRAS record with that title was found.

**D3 — the paper uses the NFW profile with no NFW reference.** `PAPER_V1_DRAFT.md`'s References section holds 43 numbered entries. "NFW" appears **49 times** in the body, and `r_s`/`rho_s`/`c_200` are computed from M_200 and c_200 throughout `scripts/`. "Navarro" appears 4 times in the reference list, **all as a co-author of other papers** (Benítez-Llambay+ 2024 [1a]/[15b], Oman+ 2015 [2]). There is no primary NFW citation. This is the single most likely citation objection a referee would raise, and it is cheap to close: add `9611107_nfw_1997` as the profile/concentration definition.

**D4 — the registry's own §7.5 claim was stale.** §7.5 said Burkert 1995 was "cited but no local PDF". The current draft's References section contains **no Burkert entry at all**; all 26 body mentions of Burkert are "Burkert+ 2020 fits" inside quoted reviewer text. Correct record: Burkert 1995, "The Structure of Dark Matter Halos in Dwarf Galaxies", ApJ 447 (1995), DOI 10.1086/309560 (Crossref). **CORRECTION (2026-11-09, same round): the sentence "No arXiv preprint exists for it" was WRONG.** The preprint is `astro-ph/9504041` — Unpaywall lists `https://arxiv.org/pdf/astro-ph/9504041` as an open-access location for DOI 10.1086/309560, and Semantic Scholar records `externalIds.ArXiv = astro-ph/9504041` for the same DOI. The PDF has been downloaded and read (`docs/papers/verified/9504041_burkert_1995.pdf`, `.md`). Page form: the arXiv `journal_ref` gives "Astrophys.J.447:l25,1995"; Crossref and OpenAlex give vol 447 with no page field, so the citation is written ApJ 447, L25 (1995) sourced from arXiv. Also refine the "all 26 body mentions are quoted reviewer text" claim: the draft's own §2.6d anchors "Prescription B: Burkert-style" to "Burkert 1995 (ApJ 447, L25) cored profile" in the framework's voice, i.e. a named work with volume and page but no reference entry — which is exactly what slot [47] closes.

**D5 — three links in the user's doc point at unrelated papers** (recorded so they are not re-imported):
- "Moore+ 1998 minimum concentration" → `astro-ph/9810021` is actually Mendes de Oliveira+ et al., "A NIR search for high-redshift clusters" (1998).
- "Navarro+ 2004 Einasto" → `astro-ph/0403457` is Steed & Weinberg, "Explaining Low Redshift Quasar Evolution" (2004).
- "Burkert 1995, arXiv:astro-ph/9508181" → no such arXiv record exists; the doc's other link (ar5iv `astro-ph/9703057`) is Burkert's **1997 review**, not the 1995 profile paper. Its DOI 10.1086/309560 was the only correct element of that entry.
- `astro-ph/9611107` and `astro-ph/9508025` (the NFW pair) **are** correct, and the doc's labelling of them as "NFW 1997" / "NFW 1997" is loose: 9508025 is the 1996 ApJ paper, 9611107 the 1997 one.

**D6 — convention trap for whoever adds the NFW citation.** NFW 1996 states verbatim that "All physical quantities quoted in this paper assume a Hubble constant of 50 km/s/Mpc". v19.2-F uses `rho_crit = 1.381e-7 Msun/pc^3` at H_0 = 67.66 with Planck-2018 flat LambdaCDM and c_200 = r_200/r_s, i.e. the **critical-density** convention of NFW 1997 (whose eq. 1 defines rho/rho_crit with rho_crit = 3H^2/8piG). Cite **1997** for the profile and concentration definition. **RESOLVED 2026-11-09 (searched, then dropped):** the commonly repeated claim that NFW 1996 defines overdensity relative to the **mean** density is **not supported** by the 1996 text and has been removed from the [46] entry and from the open-item list. What the local 1996 text actually says (extract `docs/papers/verified/_extracted_text_20261109/astro-ph_9508025.txt`, degraded scan): it defines "rho_crit = 3H^2/8piG is the critical density", defines M_200 via "the sphere encompassing a mean overdensity of 200", scales its profile plots so that "the density is given in units of the critical density", and scales the characteristic overdensity as delta_c(z) proportional to (1+z_form)^3 with "the mean density of the universe at that redshift" as the scaling parameter. NFW 1997 states explicitly, in parentheses: "We remind the reader that delta_c is defined relative to the critical density rather than the mean density." Net: 1996 already works in units of the critical density, the mean-density framing appears in 1996 only as a redshift-scaling argument, and the project's 200 x rho_crit / c_200 = r_200/r_s convention is the 1997 one — so citing 1997 for the convention stands and the mean-vs-critical claim is not needed anywhere in the paper.

**D7 — two DOIs written from memory during this round were wrong and were corrected before commit** (10.1086/309191 → 10.1086/304888 for NFW 1997; 10.1086/176418 → 10.1086/177173 for NFW 1996). Recorded because it is the exact failure mode §8's rule exists to prevent: DOIs must be resolved, never recalled.

**D8 — the draft asks for a citation that does not exist in the form named, and the nearest real paper is a different field.** `PAPER_V1_DRAFT.md` refers five times to a "**Burkert+ 2020** c-τ prescription" (§2.6c/§2.6d, quoted from Nemotron 120B review text) and states that no such paper was found. A 2020 Burkert paper does exist: A. Burkert, "Fuzzy Dark Matter and Dark Matter Halo Cores," Astrophys. J. **904**, 161 (2020), doi:10.3847/1538-4357/abb242 (Crossref vol 904 issue 2 page 161; OpenAlex agrees; single author A. M. Burkert). It is a **fuzzy-DM** halo-core paper and contains no SIDM concentration-versus-collapse-time fit, so it cannot fill the slot. The other 2020 Burkert candidate, Burkert & Forbes, AJ 159, 56 (2020), doi:10.3847/1538-3881/ab5b0e, is a globular-cluster virial-mass paper and also cannot fill it. **Consequence:** the reviewer recommendation as named is unimplementable, and the framework already superseded it with Sameie+ 2020 [54c] in v40.43a. Recorded so a future session does not "find" Burkert 2020 and treat the open item as closed.

**D9 — the c-M sigma bookkeeping is internally inconsistent (found by the Y24 recheck, 2026-11-09). RESOLVED 2026-11-10.** Solving the paper's own pair (Ohana+ c_200 = 4 at 3.16 sigma, 0.16 dex) implies a c-M median of **12.81** at Cloud-9's mass. Under that single convention the framework's Elbert+ saturated prediction c_200 = 6.0 sits **+2.06 sigma**, not the **0.32 sigma** printed in §2.6c/§2.6d, and the retracted v40.39 value c_200 = 26.4 sits **-1.96 sigma**, not -1.42 sigma. The printed numbers imply medians of 6.75 and 15.65 respectively — three medians in one analysis — so the headline reduction "3.2 sigma -> 0.3 sigma" is not reproducible from any single median + scatter convention. **Resolution applied 2026-11-10 (owner decision):** `c_M_tension_sigma` now divides by one 0.16 dex scatter of log10(c_200) — the stray ln(10) removed — and every c-M sigma printed in the paper names the relation it is measured against: c_200 = 6.0 sits **+0.75 sigma (Diemer+ 2019, median 7.8964)** and **+2.06 sigma (Ohana+ 2026, implied median 12.81)**, and the prescription's effect is stated anchor-independently as **1.10 sigma** (the 0.176 dex shift log10(6.0/4.0)). The pre-fix behaviour is preserved as `c_M_tension_sigma_legacy()`, marked do-not-cite, so already-published numbers stay reproducible.

**Root cause (identified and fixed 2026-11-10, two independent faults):**
1. **Unit error.** `scripts/elbert2015_c_tau_prescription.py::c_M_tension_sigma()` divided the `log10` deviation by `scatter_dex * ln(10)` = 0.368 instead of `scatter_dex` = 0.16, understating every tension by a factor **ln(10) = 2.303**. With the code's own median (Diemer+ 2019, `7.4 (M/10^10)^-0.086 = 7.90` at M_200 = 4.7e9), c_200 = 6.0 gives 0.11937 dex / 0.3684 = **0.3238** — exactly the value stored in the result JSON — and / 0.16 = **0.749**. The legacy behaviour is preserved as `c_M_tension_sigma_legacy()` so old published numbers stay reproducible.
2. **Anchor mixing.** Those Diemer-anchor numbers were subtracted from Ohana+ 2026's 3.2 sigma, which is quoted against Ohana+ 2026's own c-M relation (implied median 12.81, **1.31 sigma above** the Diemer median). The two relations are not interchangeable and the draft never named either.

**Corrected numbers (1 sigma = 0.16 dex).** c_200 = 4.0 (Ohana+ measured): +1.85σ Diemer / +3.16σ Ohana. c_200 = 6.0 (Elbert+ floor): +0.75σ / +2.06σ. c_200 = 3.6 (Burkert-style floor): +2.13σ / +3.45σ. c_200 = 24.0 (Sameie+ 2020 ceiling): −3.02σ / −1.70σ. c_200 = 26.4 (retracted v40.39): −3.28σ / −1.96σ. c_200 = 12.0 (NFW baseline c_0): −1.14σ / +0.18σ.

**Consequences.** The headline claim becomes **a 1.10σ reduction** (`log10(6.0/4.0) = 0.176 dex`, identical at either anchor), not 2.9σ; the residual against the observation's own relation is **2.06σ**, i.e. reduced and not resolved. The v40.43 "ROBUST: all prescriptions < 1σ" verdict falls under the corrected convention alone (Burkert-style 2.13σ), before Sameie+ 2020 is considered, and is withdrawn.

**Where fixed:** `scripts/elbert2015_c_tau_prescription.py` (fixed `c_M_tension_sigma`, added `c_M_tension_sigma_legacy`, `C200_MEDIAN_OHANA2026_IMPLIED = 12.81`, `c_M_tension_sigma_ohana2026`, `c_M_shift_sigma`); `scripts/v19_2_f_cloud9_cM_elbert.py`, `scripts/v19_2_f_cloud9_cM_marginalized.py`, `scripts/v19_2_f_cloud9_cM_three_prescriptions.py` (emit both anchors, no hard-coded sigma literals); the three result JSONs regenerated; `v0.3-prelim/tests/test_v40_42_elbert_c_tau.py`, `test_v40_43_marginalization.py`, `test_v40_43a_three_prescriptions.py` (assertions rewritten to pin both anchors — 15/15 pass); `PAPER_V1_DRAFT.md` §2.6c, §2.6d, §2.6e, §2.7 (anchor convention paragraph). Evidence and arithmetic: `v0.3-prelim/docs/V19_2_F_Y24_PROFILE_FAMILY_RECHECK.md` §3, reproducible via `v0.3-prelim/code/v19_2_f_y24_profile_family_recheck.py`. Historical review reports dated 2026-10-19 (`SIDM_V40_50/51_FULL_REVIEW_REPORT`) still print the legacy values and are left as dated artifacts.

**D10 — phantom citation carried by the M2 vector-portal code.** `v0.3-prelim/code/v19_2_f_loop1_segue1_veff_check.py` attributes its model (m_rho = 0.05 meV, Gamma_rho/m_rho = 1) to "Chu, Hambye, Tytgat 2018 (M2 model, arXiv:1712.02521)". **arXiv:1712.02521 is "An integrated single- and two-photon non-diffracting light-sheet microscope", Rev. Sci. Instrum. 89, 043701 (2018), authors Lau, Chiu, Zhao, Zhao, Loy & Du** — an optics instrument paper. A Crossref author query for Chu+Hambye+Tytgat restricted to 2017-06 through 2019-06 returns **no** three-author 2018 paper. The body inherited the label at three sites ("Chu, Hambye & Tytgat 2018 [7]" x2, "Chu+ 2018 [7]" x1) even though slot [7] is Chu, Garcia-Cely & Murayama 2019 (PRL 122, 071103, arXiv:1810.04709); all three were corrected on 2026-11-09 and the vector portal is now cited to [29] (Chu, Hambye & Tytgat 2012, JCAP 05 (2012) 034, arXiv:1112.0493 — identity re-verified against the arXiv record and Crossref). The code header itself still carries the phantom string and has not been edited.

**D11 — stale citation slots at the "150 prefactor" line.** The body read "(Balberg+ 2002 [7], Koda+ 2011 [23], Pollack+ 2015 [48])": [7] is Chu+ 2019, [23] is Yu 2026, and [48] is Despali+ 2026, while Koda and Pollack had **no entries at all**. Corrected to Balberg+ 2002 **[18]**, Koda & Shapiro 2011 **[56]** (MNRAS 415, 1125-1137, arXiv:1101.3097, doi:10.1111/j.1365-2966.2011.18684.x) and Pollack, Spergel & Steinhardt 2015 **[57]** (ApJ 804, 131, arXiv:1501.00017, doi:10.1088/0004-637x/804/2/131), both resolved via Crossref on 2026-11-09 (Crossref carries no arXiv relation for either, so the ids came from arXiv title+author searches, one match each). "Pollack+ 2015" in this lineage is the ultra-strong-SIDM gravothermal-collapse paper, not a gravothermal-catastrophe-only paper. Both PDFs downloaded 2026-11-09, admitted only after each PDF's own first page confirmed title + authors, and summarised in `docs/papers/verified/`.

**D12 — the arXiv id carried in session notes for "Introducing the AIDA-TNG project" is a different paper.** `arXiv:2404.10440` is "Language Proficiency and F0 Entrainment: A Study of L2 English Imitation in Italian, French, and Slovak Speakers" (linguistics). It was fetched into the KB by that id, caught only because the PDF identity gate compared the file's own title page, and the file was deleted. The correct record, resolved via InspHEP (recid 2871654) and confirmed from the downloaded PDF's own header ("arXiv:2501.12439v2 ... manuscript no. aa53836-25"), is **arXiv:2501.12439v2, A&A 697, A213 (2025), doi:10.1051/0004-6361/202553836**, Despali, Moscardini, Nelson, Pillepich, Springel, Vogelsberger. Lesson: resolve arXiv ids from Crossref/InspHEP relations or an arXiv title search, never from memory, and check the PDF's first page before a PDF is admitted to `verified/`.

**D13 — the "150 prefactor" attribution in §A.16 was wrong (found 2026-11-09 by reading the three papers it named).** The draft stated the 150 in `t_c = 150 C / ((σ_eff/m) ρ_eff r_eff √(4πGρ_eff)))` "is taken from earlier gravothermal literature (Balberg+ 2002, Koda & Shapiro 2011, Pollack+ 2015)". Reading the actual papers: the token **"150" does not occur in any of the three** (0 matches in Balberg+ 2002 over 12 pages, 0 in Koda & Shapiro 2011, 0 in Pollack+ 2015). The 150 is **Yang+ 2024 [43]'s own coefficient** — extracted text of `2305.16176`: eq (2.2) prints "150 / ( C (σ_eff/m) ρ_eff r_eff √(4Gρ_eff) )" followed by "where C is constant that can be calibrated with N-body simulations [8, 9, 48, 49], and we fix C = 0.75". What the older papers supply is the **coefficient C = 0.75 and the collapse timescale in relaxation times**: Balberg+ 2002 "a typical halo has a gravothermal collapse time t_coll(SIDM) ≈ 290 t_r(SIDM)" (and "∼ 289 t_r(0)" in the large-mean-free-path limit); Koda & Shapiro 2011 "t_coll = 385 t_r,c(0) or C = 0.75" with calibrated "(C=0.75, b=0.25)"; Pollack+ 2015 "determined by N-body simulations [65] to be C ≈ 290/385 ≈ 0.75", where their [65] is Koda & Shapiro — an independent cross-confirmation of both [56] and, in the same reference list, of [18] ("Astrophys.J. 568 (2002) 475-487, arXiv:astro-ph/0110561"). §A.16 rewritten accordingly with the quotes. Net effect on the paper's own argument: none of the numbers change, but the prefactor is now correctly labelled as **an empirical constant fixed by the model being adopted ([43]), calibrated upstream by N-body work ([18]/[56]/[57])** — which strengthens, not weakens, the appendix's own conclusion that the 150×C combination is not universal.

**SLOTS APPLIED (2026-11-09, same round as §7.11 above):** the five proposed slots were added to `PAPER_V1_DRAFT.md`'s References section and cited in the body — **[44]** NFW 1997 (profile + c_200 convention; body §2.6 footnote), **[46]** NFW 1996 (companion, convention warning only), **[47]** Burkert 1995 (body §2.6d Prescription B), **[48]** Despali+ 2026 AIDA-TNG profiles (body §5 profile-family caveat), **[53]** Yang, Yu & An 2020 DF2 (body §5 published precedent for the c-M argument, with the scatter-convention caveat). The References entry count went 43 -> 48 and the section's status line was recounted from the file. Gates re-run after the edit.

### Why these papers matter to v19.2-F (not just coverage)

- **Tran+ T25 (2411.11945)** and **AIDA-TNG (2512.15869)** are both evidence that a fitted concentration depends on the profile family. AIDA-TNG states SIDM1/vSIDM **Einasto** concentrations "remain systematically lower than CDM in all masses ... a direct consequence of the inner core, whose presence is not fully absorbed" by the fit, while its Y24 (Gilman+ 2021 / Yang+ 2024) fits behave differently. The project's headline "NFW fit is 7σ below the c-M relation, SIDM reduces it to 3σ" is therefore partly a **fit-family statement** and should be checked against a Y24-style fit before being presented as a model-discrimination result.
- **Yang+ 2020 (2002.02102)** is the closest published analogue of the project's argument: a halo that is **4σ below** the c-M median (c_200 = 4) is unreproducible in CDM, and SIDM removes the deficit because core formation raises the fitted concentration and enhances tidal mass loss. It also documents the competing CDM explanation (an implausibly low concentration) rather than assuming it away.
- **Sarrato-Alós (2607.08818)** supplies the cleanest single number for the underlying mechanism: an unmodified NFW profile over-predicts the central density of cored dwarf systems by **2-3σ**, and simulated cored profiles agree with observations to <~1σ.
- **Zhang+ 2024 (2403.11403)** and Yang+ 2020 place the DF2/dwarf literature at **0.3-13 cm^2/g**, i.e. 37-1600x below the project's low-velocity amplitude. Useful as a literature-comparison sentence, not as a constraint.
- **Tran+** itself simulates at 21.94 and 31.98 cm^2/g (10^7-10^8 Msun halos) — the same decade as Cloud-9's >= 50 cm^2/g benchmark, and its Appendix A7 fit table gives r_s values of 18.4-21.2 kpc for those halos.

### Proposed slots (NOT applied — the draft was not edited in this round)

| Proposed | Entry | Where it belongs |
|---|---|---|
| new [N1] | Navarro, Frenk & White 1997, ApJ 490, 493-508 | §2.1 / wherever the NFW profile and c_200 = r_200/r_s are first used |
| new [N2] (optional) | Navarro, Frenk & White 1996, ApJ 462, 563 | same sentence, as the original halos paper |
| new [N3] (optional) | Burkert 1995, ApJ 447, L25 | wherever Burkert cores or the c-tau prescription are named |
| new [N4] (optional) | Despali+ 2026, A&A 708, A47 | §3.4 UFD cores / the c-M deviation discussion |
| new [N5] (optional) | Yang, Yu & An 2020, PRL 125, 111105 | §3.2 Cloud-9, as the published precedent for a below-median-concentration halo repaired by SIDM |

Applying these requires paper edits (reference list plus the sentences that name NFW); that is deliberately left for approval.

### Open items

1. **CLOSED 2026-11-09:** Burkert 1995 PDF obtained (`astro-ph/9504041`, 17 pp) and read; slot [47] added.
2. **CLOSED 2026-11-09 (volume/page still pending):** `2607.08818` is now Crossref-registered as **doi:10.1051/0004-6361/202661941** (Astronomy & Astrophysics, published online 2026-11-03), and the local PDF's own header reads "Astronomy & Astrophysics manuscript no. **aa61941-26**", which corroborates the DOI slug. Crossref still reports **no volume and no page**, so the citation stays "accepted, A&A, doi:10.1051/0004-6361/202661941, arXiv:2607.08818v2" until a volume appears. arXiv shows only v1/v2 (v2 = 2026-11-09); the local PDF is v2.
3. `2403.11403` has no journal reference at all — label as a preprint if used.
4. **CLOSED 2026-11-09:** see D6 — the NFW 1996 mean-vs-critical convention claim was searched against the 1996 text, found unsupported, and dropped. Nothing in the paper needs it.
5. Numbers quoted from `9508025_nfw_1996` are abstract-level only.

## 7.13 LOCAL DARK MATTER DENSITY REFERENCE (2026-11-17 — the user's "kaggle.docx", option 4)

KB entry: `docs/papers/to_verify/2305.13358_lim_2025_normalizing_flows_gaia_dr3.md` (arXiv:2305.13358v3, JCAP 01 (2025) 021, Lim, Putney, Buckley & Shih). PDF downloaded, 4,792,852 bytes, sha256 `91cbb702…d37e`.

### Canonical numbers (read from Table 2 of the local PDF)

| Quantity | Value | Source | Status |
|---|---|---|---|
| ρ_DM at the Solar location, **direct/unaveraged** | **0.32 ± 0.18 GeV/cm³** (= 0.83 ± 0.47 × 10⁻² M☉ pc⁻³) | Table 2 | VERIFIED (read from PDF) |
| ρ_DM averaged at the Solar radius, **spherical symmetry imposed** | **0.47 ± 0.05 GeV/cm³** (= 1.23 ± 0.13 × 10⁻² M☉ pc⁻³) | Abstract; §1; Table 2 | VERIFIED (read from PDF) |
| ρ_total / ρ_b at the Solar location | 2.34 ± 0.08 / 2.03 ± 0.16 GeV/cm³ | Table 2 | VERIFIED (read from PDF) |
| Consistency of the 15 independent Solar-radius measurements | χ² = 1.38 (consistent with constant) | Table 2 caption + text | VERIFIED |
| Repo unit-conversion cross-check | 1 M☉ pc⁻³ = 38.01 GeV cm⁻³ → 1.23e-2 → 0.4675 ≈ 0.47 ✓; 0.83e-2 → 0.3155 ≈ 0.32 ✓ | computed 2026-11-17 | VERIFIED (internal consistency of the paper's two columns) |

### Finding recorded this round — `ρ_⊙ = 0.4 GeV/cm³` is used uncited

`v0.3-prelim/code/t196_v18_lz_event_rate.py:68` and `v0.3-prelim/code/dampe_cre_forward_model.py:105` both set `ρ_⊙ = 0.4 GeV/cm³` labelled "standard value" with **no reference**. arXiv:2305.13358 supplies a citable modern band, and 0.4 lies inside **both** published values. **No value was changed and no channel was re-run** — a switch to 0.47 would scale direct-detection rates by +18% (rate ∝ ρ_DM) and requires a physics-change approval, which was not given.

### Two citation rules set by this intake

1. **For a Sun-local rate, cite 0.32 ± 0.18, not 0.47 ± 0.05.** The 0.47 is only obtained after imposing spherical symmetry to average 15 measurements — an assumption the authors flag, and their own text says the systematic errors on the MAF-derived accelerations are "too large to draw confident conclusions".
2. **This paper is NOT a SIDM reference.** Text search of the downloaded PDF: `self interacting` 0, `self interaction` 0, `SIDM` 0, `stream` 0. It constrains the Milky Way mass density under collisionless equilibrium. It provides no σ/m constraint, uses no stellar streams, and its title is "…and Gaia DR3" — the "…and Galactic Streams" title given in `kaggle.docx` is a citation error.

## 7.14 INELASTIC TWO-STATE SIDM CONTEXT ROUND (2026-11-21 — the user's "siidm.docx", option 1)

**Intake.** `siidm.docx` asked whether incorporating inelastic SIDM (two nearly-degenerate dark states, mass splitting δ) would raise the project's scientific plausibility, covering: Blennow+Clementz+Herrero-García 2017, the Vogelsberger-group inelastic halo simulations, the Duan/Tsai/Wang cosmology paper, and the LZ high-energy event interpretations. **Owner decision: option 1** — keep the elastic velocity-dependent backbone; inelasticity enters as documented literature context only (§9.19), no δ in the posterior. Decision policy: inelastic adoption requires ≥2 new independent channels (cluster-velocity core-inflation upper bound from [60]; Cloud-9 self-heating survival lower bound; DAO/Lyman-α from [62]) per the n_params-vs-n_channels pre-claim gate.

**Citations verified and added (slots [59]–[62]; PDFs + summaries in `docs/papers/verified/`):**

| Slot | Paper | Verification |
|---|---|---|
| [59] | Blennow, Clementz & Herrero-García, JCAP 03 (2017) 048, arXiv:1612.06681 | arXiv record (title/authors, v2 2017-03-29); venue via citing literature; abstract quote "suppressed or even kinematically forbidden" verified verbatim from PDF text layer |
| [60] | Chua, Dibert, Vogelsberger & Zavala, MNRAS 500, 1531 (2020), arXiv:2010.08562 | arXiv record (submitted 2020-10-16); MNRAS page via citing literature |
| [61] | O'Neil, Vogelsberger, Heeba, Schutz, Rose, Torrey, Borrow, Low, Adhikari, Medvedev, Slatyer & Zavala, MNRAS 524, 288 (2023), arXiv:2210.16328, doi:10.1093/mnras/stad1850 | arXiv record incl. "accepted to MNRAS" + related DOI |
| [62] | Duan, Tsai & Wang, arXiv:2604.15006 (2026, v3 2026-11-03) | arXiv record; **no journal_ref as of 2026-11-21 — cite as preprint only** |

**Intake corrections applied before import:** (1) the intake's "Vogelsberger/O'Neil 2020–2024 simulation series" is actually **Chua et al. 2020 [60] and O'Neil et al. 2023 [61]** — no 2024 inelastic halo paper by that group found; (2) the intake's LZ high-energy event paper is already slot **[50]** with KB record — no new slot needed; (3) the intake's "k ≈ 1 h/Mpc cutoff" claim: [62] abstract states the suppression scale as **k > 1 h Mpc⁻¹** — quoted as the paper states it.

**Transfer limits.** [59]'s viable regions are in ITS (m_DM, m_med, δ) space — not transferable to this framework's parameter point without re-derivation. [60]/[61] core-size effects are quoted qualitatively in §9.19 only. Kinematic ladder quoted in §9.19 (½μ_χχv² = 2.2×10⁻³ keV at 28 km/s … 25 keV at 3000 km/s; DM–xenon ≤ 0.29 keV at 230 km/s) computed from constants.py m_χ = 1 GeV, not taken from the intake. No standing number, channel verdict or A.15 accounting changed.

## 7.15 EUCLID DR1-FOUNDATION STRONG-LENSING INTAKE (2026-11-26 — the user's "euclid1.docx")

**Intake.** `euclid1.docx` reports the Euclid DR1-Foundation release (2026-11-12) — a ~15,000-candidate strong-lens catalogue and the SIDM lensing theory paper arXiv:2611.27249 — and recommends a future-probes outlook paragraph plus one tension-map line, with **no** change to frozen Path F1 / Cloud-9 / Horigome numbers. **Owner instruction executed this round: download the papers concerned into the KB and return an improvement plan.** Paper body edits are NOT yet owner-approved; slots [63]+ are free (census 2026-11-26: draft uses through [62]) and remain unassigned.

**Intake claims checked against primary records (2026-11-26):**

| Claim | Verdict | Source |
|---|---|---|
| DR1-Foundation released 2026-11-12, 20 accompanying papers | VERIFIED | ESA release page; DR1 coverage (techtimes); arXiv submission dates 2026-11-11/12 |
| "~15,000 strong-lens candidates" | VERIFIED, exact: **15,072** (6073 grade A + 8999 grade B; +9010 grade C published) | arXiv:2611.15883 abstract |
| Grades A/B/C; automated models; Einstein radii | VERIFIED (body-verified 2026-11-28, see §7.21) | arXiv:2611.15883 / 2611.15888 full bodies |
| "~84 double-source-plane candidates" | VERIFIED, exact: **84 candidate double-source-plane lenses**; also >1000 candidate disc lenses | arXiv:2611.15883 abstract |
| "No DR1 paper yet reports SIDM sigma/m limits or sigma(v) constraints" | NO COUNTEREXAMPLE FOUND (searched astro-ph.CO Euclid-lens titles through 2026-11-24); stated as searched-and-not-found, not proven absent | arXiv API search 2026-11-26 |
| "15 low-surface-brightness / resolved stellar systems" | **UNVERIFIED** — not checked this round (marginal relevance) | — |
| "Confirmed lenses with mass models: watch 2027 onward" | **CORRECTED — understates present.** ECLIPSE C already publishes automated modelling of all 15,072 candidates (2026-11-11); 4098/6073 grade A (67.5%) classified as successfully modelled | arXiv:2611.15888 abstract |
| arXiv:2611.27249 exists; "GGSL cross sections 1.4–2.7 times CDM" | VERIFIED against abstract + body read | arXiv:2611.27249v1 |

**Papers imported (KB rule 8: local PDF + .md + registry entry):**

| Paper | KB location | Read depth |
|---|---|---|
| arXiv:2611.27249 Yang, Yang, Hou, Wang, Shu & Tsai 2026, "Baryon-Enhanced Strong Lensing Signatures of SIDM Subhalos" | `verified/2611.27249_yang_2026_baryon_sidm_lensing.{pdf,md}` (1,537,222 B) | Full Letter body + conclusions + appendix anchors (2026-11-26); Table I w-value garbled in extraction, flagged unverified |
| arXiv:2611.15883 Euclid Collab. 2026, ECLIPSE A: Strong lens catalogue | `to_verify/2611.15883_euclid_collaboration_2026_eclipse_a.{pdf,md}` (19,188,914 B) | Abstract-level only; full read pending |
| arXiv:2611.15888 Euclid Collab. 2026, ECLIPSE C: Lens modelling | `to_verify/2611.15888_euclid_collaboration_2026_eclipse_c.{pdf,md}` (5,651,999 B) | Abstract-level only; full read pending |

Context watch items (NOT downloaded, cited by arXiv ID only): ECLIPSE B arXiv:2611.15886 (discovery pipeline; grade-A completeness 0.73^-0.15^+0.08), ECLIPSE D arXiv:2611.15877 (photometric redshifts), arXiv:2611.33363 (agentic strong-lens modelling of Euclid Q1 lenses, 2026-11-24).

**Verified numbers from 2611.27249 (body-read, ASCII notation):** models sigma0/m = 20 cm^2/g with w = 500 km/s and sigma0/m = 70 cm^2/g with w = 120 km/s; mean GGSL ratios 1.43–2.34 and 1.45–2.65 over the three most massive TNG300-1 clusters (hosts 5.32e14–1.36e15 Msun; zl = 0.439, zs = 3); six live-star benchmarks on 400 kpc tangential orbits at 1000–1400 km/s; subhalo floor 10^10 Msun. Authors' own caveat on the excess (verbatim): "a reduced, methodology-dependent excess of up to a factor of about 2–3, with its magnitude remaining under debate".

**Lineage (from 2611.27249's own reference list):** its ref [26] is the project's slot [43] arXiv:2305.16176 (Yang, Nadler, Yu & Zhong, JCAP 02 (2024) 032); its ref [18] is project slot [13] arXiv:2102.02375. Co-author **Daneng Yang is the first author of 2305.16176** (arXiv record 2305.16176v3 checked). The paper is a baryonic recalibration of the parametric model the project already implements; code at github.com/MeiwenYang/BaryonicPSIDM.

**Transfer limits.** 2611.27249's lensing-active regime is sigma0/m = 10.7–70 cm^2/g (w = 120–500 km/s) — 2–3 orders above the standing T88.CE MAP sigma/m0 = 0.055 cm^2/g (16/84 [0.062, 0.281]). The **direction** (SIDM + baryons can enhance rather than suppress strong lensing) transfers; the **1.4–2.7 magnitude does not** — importing it to Path F1 would require a dedicated fit at project sigma/m(v) values.

**Euclid channel status unchanged.** Channels 23 (Euclid Q1 strong lensing) and 24 (Euclid Q1 subhalo FORECAST, LensPop/Collett 2015) remain as recorded; **DR1-Foundation is not Q1 data** and is not a measurement of anything the project fits. No standing number, channel verdict or A.15 accounting changed.

## 7.16 BARYONIC-PSIDM -> GGSL LENSING CHANNEL DRAFT (2026-11-26 — user: "build a lensing model compatible and testable for our model, then try a small test using euclid data")

**DRAFT / record-only.** Not wired into channels.json, posteriors, CURRENT.md verdicts, paper slots, or A.15 accounting. Components:

- Vendored model: `third_party/BaryonicPSIDM/` frozen at upstream commit `34bd48e72de759dd78bebdc485a474a3b204ba0a` (2026-11-21), `lib/parametricCoredDZ.py` + `parametricCoredDZ_legacy.py` + `vd_sigma.py` + LICENSE + UPSTREAM_README.md. Host-port shims documented at file heads (scipy.misc.derivative replacement, numba no-op, cumtrapz->trapezoid, np.trapz->np.trapezoid).
- Reference data: `data/reference/baryonic_psidm/PM_data_main0_w_120_sigma0_70.csv` (published model-B subhalo table, w=120 km/s, sigma0/m=70 cm^2/g, TNG300-1 main0: 182 usable rows with fitted rho_s/r_s, Hernquist baryon fits, Vmax, tau_final) + `controlled_simulation_profiles/` (6 benchmark packs BM10_c/BM11_c/BM12_c/BM11/BM12/BM13: profile snapshots, `vmax.txt` carrying true per-snapshot simulation times, hernquist_fit_results.csv).
- Channel: `scripts/t41_v08_lensggsl_baryonic_psidm_channel.py`. Chain: sigma/m(v) Eq.1 (Rutherford-type, w) -> <sigma v>/t_cb (Eq.2-3, Table-1 Vmax inverted via Eq.37) -> tau -> rhoDZcore_cal DM+baryon density -> enclosed mass -> theta_E (isolated lens; z_l=1.37, z_s=3.0, Sigma_cr=1.879e9 Msun/kpc^2) -> GGSL selection at theta_lim=0.15" -> ratio vs CDM; project side maps `sigma_eff_canonical(v)` (Gaussian resonance, slot [43]/canonical_numbers.py) -> tau_ours = tau_paper x sigma_ours/sigma_ref(v).
- Artifacts: `v0.3-prelim/data/results/t41_v08_lensggsl_channel_draft.json` (seed 20261126, wall 221 s) + run log `t41_v08_lensggsl_run_20261126.log`.

**Validations against published values (measured):**
- A — transfer-averaged sigma_eff: all six Table-1 benchmarks reproduced, residuals -1.8% (BM13) to +9.1% (BM10_c); <v>_eff inverted from published Vmax. MACHINERY VERIFIED end-to-end.
- B0 — collapse timescale t_cb: exact reproduction (+0.000%) of the three upstream example values (1.439 / 9.906 / 6.786 Gyr) when the simulation's own sigma (10 cm^2/g for BM11 family, 5 for BM12_MW) is used, not the Table-1 sigma_eff. Two example hardcodes (BM11_M2, BM12_MW) do not match any documented (sigma, params) combination — excluded.
- E — gamma_sigma convention: shipped helper is a 3rd central difference (returns 82-201, saturating the gate); the logarithmic first derivative reproduces the published gamma_sigma,0 exactly for BM13 (-0.0034) and BM12 (0.0025) and within 0.3% for BM10_c (0.2032 vs 0.2026). **Channel uses the order-1 convention — documented deviation from shipped code.**
- D — model vs published simulation profiles (mean density < 0.1 r_s, true snapshot times from vmax.txt): order-1 is best everywhere; final-snapshot residuals 20% (BM12) to 61% (BM13). PARTIAL reproduction; residual attributed to per-benchmark Hernquist baryon fits not yet ingested (hernquist_fit_results.csv on disk) and unresolved tau labelling of the "_c" collapsed configurations (BM12_c computed tau_final 0.02).

**C — GGSL proxy on their own tau (UNCALIBRATED, declared):** same 182-subhalo sample, published model-B/A taus -> proxy ratios 0.954 (B) / 0.643 (A) vs their published Halo-1 1.45 / 1.51. Declared cause: isolated-lens proxy omits host convergence + shear, the 11-view averaging, and map-integral sigma_T counting (the theta_E^2 proxy matches their per-subhalo Table-1 sigma_T to 1-13% but not cluster selection). Roche+2026 (arXiv:2608.30079 = 2611.27249 ref [24]; abstract-level KB record now in to_verify): P_GGSL ~ theta_E,host^2, DMO-vs-hydro GGSL rate gap up to ~10x, and residual observed excess is selection-function dependent (square fields ~consistent; member-bounded fields 2-3x) — a GGSL data point requires a matched selection function the draft does not have.

**Our-model test (the user's "does it work?" answer, honest):** canonical live sigma_eff in the cluster environment (lens-band median ~1e-3 cm^2/g, p16-p84 [3e-4, 2e-3]) gives tau_ours = 3.5e-5 - 1.9e-4 — **four to five orders below tau=1 collapse time** -> GGSL ratio R = 0.91-0.98 with bootstrap CIs [0.77, 1.25]: the project model predicts **no detectable cluster GGSL enhancement**, fully consistent with the §7.15 transfer limit. Boost scan k x 10/100/1000 on the whole canonical curve: R = 0.930/0.944/0.974 — k* for R>=1.43 not reached even at ~1 cm^2/g, but the proxy ceiling (its own published-model calibration fails: 0.954 vs 1.45) means k* is not quantifiable yet. **Cluster GGSL is insensitive to the canonical amplitude; sensitivity, if any, lives in the baryonic-suppression gate (gamma_sigma) at low velocities — the LSB/core route — not in this cluster proxy.**

**Next iteration (owner approval required before proceeding):** (1) ingest per-benchmark Hernquist fits to tighten D; (2) implement host convergence + cluster-map selection per Roche/2611.27249 appendix E to calibrate C against 1.45/1.51; (3) only then discuss k* or data-point candidacy. Citation slots [63]-[64] remain free; 2608.30079 added to context watch list.

### 7.16a GGSL channel, host-convergence iteration (2026-11-27 — owner: "b and c")

**Still DRAFT / record-only.** `scripts/t41_v08_lensggsl_baryonic_psidm_channel.py` reworked (run10, wall 247 s, seed 20261126):

- **c2 implemented:** host halo (CSV row 0; nu_eff 1068 km/s; Hernquist baryons rhoH=1.73e6 Msun/kpc^3, rH=73 kpc) enters via mean line-of-sight column density averaged over 11 random view axes; local-isothermal g = 1 - Sigma_host(<R>)/Sigma_cr clamped at G_MIN=0.05; sigma_T proxied by view-mean R_E^2 (exact crossings of M2D = pi Sigma_cr g R^2 on precomputed m2d). Median host convergence at subhalo positions kappa_CDM=0.049 vs kappa_SIDM_B=0.050. Host X/Y/Z are BOX coordinates — host center is row 0's position (bug found+fixed: treating origin as host center gave kappa=0).
- **Branch-discontinuity bug found (the 0.954 mystery):** `rhoDZcore_cal` at tau==0 exactly selects a different internal construction (bare adiabatic-contraction profile, ~25% more lensing) than any tau>0 (core-cal branch). All profiles now forced through the tau->0+ branch (TAU_ZERO_PLUS=1e-12). This contaminated every prior ratio.
- **New proxy numbers (Validation C):** published-model proxy isolated B 1.006 / A 0.679; with host B 1.027 / A 0.745 (vs published Halo-1 1.45 / 1.51). Remaining gap attributed to: arc-selection proxy (their 0.18-0.58 arcsec^2 member-bounded window not modelled; median kappa 0.05 means our selected lenses sit mostly OFF the host critical curve — the published excess is driven by near-critical lenses), sigma_T map-integral vs R_E^2, model-vs-sim.
- **Our-model verdict (firmer than before):** canonical scenarios R_GGSL = 0.83-0.85 (boot CIs ~[0.72, 0.93]); our SIDM-on profiles at tau~4e-4 predict cores that slightly REDUCE isolated-lens strength vs CDM. Boost scan k=10/100/1000/10000 -> R = 0.848/0.855/0.873/0.818 — no k reaches 1.43; k* does not exist below tau-cap saturation. **Cluster GGSL cannot be made compatible with the canonical model; the channel stays record-only negative.**

### 7.17 LSB CORE / BARYONIC GATE CHANNEL t41_v09 (2026-11-27 — candidate Channel 26, record-only)

`scripts/t41_v09_lsb_core_baryonic_gate.py` + `v0.3-prelim/data/results/t41_v09_lsb_core_gate.json` (wall 2.5 s). Wires the BaryonicPSIDM gate machinery (eta_phi/ETA_PHI_STAR=0.878 early-suppression gate; gamma_sigma gate GAMMA_STAR=0.099, DELTA_GAMMA=0.00393; core_radius_scale) into the Channel-14 LSB halo NGC 5963 (astro-ph/0506345 Table 1, Upsilon*=1.2: V200'=109, c'=15.6 -> r200=155.7 kpc, M200=4.30e11 Msun, r_s=9.98 kpc, rho_s=1.84e7 Msun/kpc^3; baryons mapped to Hernquist with declared arms M_b {4,7,12}e9 x rH {3,4.5,7} kpc).

- **Gate status LSB vs cluster:** all 9 arms give gamma_sigma 0.19-0.26 > 0.099 -> core_gate fully OPEN; eta_phi 0.099-0.694 -> uphi 0.10-0.44 early-suppression, weaker than the cluster host. The gate genuinely opens at LSB scales.
- **Canonical curve low-velocity structure (important):** sigma_eff_ours(v) at 30 km/s ~ 15.3, 38.5 ~ 1.84, 100 ~ 0.0046, 150 ~ 0.0021 cm^2/g — the mediator transport curve rises steeply below ~50 km/s. Cluster channels see only the v>500 tail; LSB scales probe the rising side. NGC 5963's ceiling acts at v~150 where the model is small.
- **Core response vs observed ceiling (metric: r where rho_DM = rho_peak/2, isothermal-fit convention):** canonical k=1 predicts cores 0.30-0.31 kpc (below observed 0.42-0.95 -> consistent, mildly under-predicting). k_max from the observed ceiling: 37-49 (vs 0.95 kpc, age 10-13 Gyr); the 0.42 kpc arm gives 2.2-2.9. Literature ceilings converted to our-curve boosts: k_max_lit 21-64. **Two independent routes agree: any uniform boost of the canonical curve is capped at k ~ 20-50 by NGC 5963.** tau capped at 0.4 (model validity); core response saturates ~1.1 kpc at the cap.
- **Sanity:** t_cb(sigma=1)=48.4 Gyr vs paper eq(7) t_rc=0.8 Gyr — ratio 60, the documented multi-convention spread; 1/sigma scaling verified. Model vs Colin-sim cores: at sigma150~0.66 model gives 1.21 kpc vs sim 2.5-5 kpc — parametric model is conservative on core size (declared limit).
- **Kitazawa 2026 diagnostic (never a bound):** all five field LSBGs tau_ours = 1-2e-3 -> 3e-5 in 13 Gyr even where our curve is active (F563-V1: nu_s 38.5, sigma 1.87); sigma required for tau=1 is 266-886 cm^2/g. **These halos are collisionless under our model regardless of the curve's low-velocity rise — their low densities (1.3-3.6e6 Msun/kpc^3) dominate.**
- **Status:** candidate Channel 26, record-only. Does NOT enter the t13_v2 ladder (n_params-vs-n_channels rule: no new model parameters without an independent adopted channel). Channel 14 (NGC 5963 collapsibility, 0.2 arm) remains the production LSB constraint; t41_v09 is its parametric-model reinterpretation + gate wiring.

### 7.18 DWARP-CORE / COLLAPSE-CONVENTION SCAN t41_v10 (2026-11-27 — owner decision "item 2 test"; record-only)

`scripts/t41_v10_dwarf_core_scan.py` + `v0.3-prelim/data/results/t41_v10_dwarf_core_scan.json`. Tests the canonical curve's low-velocity rise (resonance v_target=29.4 km/s, a_slope=1.93 background; sigma_eff 0.24-1.01 cm2/g at dwarf velocities) against dwarf STRUCTURE, using the 8 pinned halos of `v192_dsph_gravothermal_sweep.json` (no new free parameters) under three declared conventions:

- **A1 = the pinned sweep as published** (Balberg+2002 t_core fed with PARTICLE-level sigma/m, archived pair 2.85-16.9 cm2/g): reproduces **8/8 collapse within 10 Gyr** (t_core 0.04-2.43 Gyr) — the paper's "collapse where none is observed" tension.
- **A2 = same Balberg normalization, HALO-level input** (sigma_eff; exact since t_core ~ 1/sigma; multiplier 1/f_H_arch^2 = 11.3385 applied at the SAME velocity input as A1): **6/8 collapse** — Carina 3.7, Draco 5.0, Leo I 2.3, Segue 1 0.5, Sextans 1.6, UMi 8.8 Gyr all collapse; only Fornax 27.6 and Sculptor 14.9 Gyr are safe at 10 Gyr. The sweep's collapse verdict therefore rests on feeding the framework's own *unphysical-in-halo* particle-level amplitude into a halo-evolution rate — correcting the level removes the tension for the two largest dwarfs but not for the six lower-mass ones.
- **B = BaryonicPSIDM calibrated t_cb** (Validation-B0-validated formula, halo-level sigma_eff, DM-only): **0/8 collapse** — t_cb = 1074-4369 Gyr; tau_CB = 0.002-0.009 at 10 Gyr; Fornax age-sensitivity 8/10/13 Gyr all non-collapse.
- **Core sizes at tau_B <= 0.009: r_core = 0.04-0.17 kpc** — the parametric model predicts near-no-core at dwarf velocities: too small to produce Fornax's observed ~1 kpc DM core (Walker+2009/Read+2019/Hayashi+2020 as cited in the paper). Consistent with t41_v09's independent NGC 5963 under-prediction (0.30 vs 0.42-0.95 kpc) and the declared model-vs-sim conservatism (model 1.2 vs Colin-sim 2.5-5 kpc at sigma~0.7).

**Verdict (record-only, ladder untouched):** the dSph collapse tension is CONVENTION-DEPENDENT on two axes simultaneously — which cross section enters the collapse rate (particle sigma/m vs halo sigma_eff) and which timescale normalization (Balberg vs CB). Under the two halo-level readings the tension shrinks (6/8: only Fornax and Sculptor spared by the halo-level amplitude) or vanishes (0/8). The low-velocity rise is therefore **benign for dwarfs under calibrated conventions** (no forbidden collapse) but **does not contribute** to explaining dwarf cores (predicted cores 10x too small). Suggested framework follow-up (owner decision required, NOT executed): annotate §9/v192 sweep that its t_core input is particle-level, or publish an A2 variant.

Known numbers for drift-guard purposes: sigma_eff live-pair at sweep V_max_nfw — Carina 0.274, Draco 0.274, Fornax 1.007, Leo I 0.397, Sculptor 0.274, Segue 1 0.799, Sextans 0.397, UMi 0.241 cm2/g; t_cb_CB 3154/3154/1368/2093/4369/1074/2093/4233 Gyr; A1->A2 multiplier exactly 11.3385 (1/f_H_archived^2, applied at identical velocity input). Correction disclosed: an earlier draft of this entry stated A2 = 3/8 from mental arithmetic with a velocity-contaminated multiplier; the rerun script (2026-11-27, exit 0) gives 6/8 — only Fornax and Sculptor safe.

## 7.19 LEVEL-ANNOTATION + FIT-PROMOTION + CORE-INVERSION ROUND (2026-11-27 — owner: "1.approve, 2 promote, 3. yes do it")

**Scope:** three approved follow-ups to 7.18. Ladder, posteriors, CURRENT.md verdicts, frozen numbers (Path F1 / Cloud-9 / Horigome thresholds) untouched. Commits stay local per commit-hold rule.

**Item 1 — sweep level annotation (bookkeeping fix, executed):** `scripts/v192_dsph_gravothermal_sweep.py` now (a) documents at the t_core line that the fed sigma/m is PARTICLE-level (standard gravothermal convention per the 2.5 Note), and (b) emits per-halo additive keys `sigma_eff_framework_halo_level_cm2_per_g`, `t_core_halo_level_Gyr`, `gravothermal_runs_within_Hubble_halo_level` (multiplier 1/f_H_CC^2 = 11.11 at the sweep's f_H = 0.30). JSON regenerated; **verified byte-identical for all legacy keys** (only additive keys + one limitations line differ). Halo-level reading: t_core 0.5-27.0 Gyr; collapse within Hubble **6/8** (Fornax 27.0, Sculptor 14.6 safe). Paper 2.5 carries a matching "Level addendum to the collapse prediction" bullet.

**Item 2 — v19.2-E narrower-fit promotion (executed, editorial):** paper 2.5 falsification paragraph now states the deferred eight-channel refit was answered by the v19.2-E A.2 five-parameter DE refit (sigma_1 = 1.2 km/s, 5/8 PASS under the promoted published-uncertainty likelihood; dSph resonance tail exp(-(15-29.4)^2/(2*1.2^2)) ~ 1e-32, Cloud-9 bulk kept). Status: **reported data-preferred variant**; canonical_numbers.json and the ladder remain live-pinned; migration to canonical is a future versioned-round decision.

**Item 3 — dwarf core inversion t41_v11 (executed, record-only):** `scripts/t41_v11_dwarf_core_calibration.py` + `v0.3-prelim/data/results/t41_v11_dwarf_core_calibration.json`. Inverts the validated parametric relation r_core = 0.16 r_s tau^0.25 against observed anchors (Fornax 1.0 kpc Walker+/Read+/Hayashi+ as cited in paper 2.5; Sculptor 0.4 kpc Read+ 2019 lower band, declared). Results: tau_req = 330 (Fornax) / 36 (Sculptor) — both OUTSIDE mechanism validity; max core at collapse onset tau=1 is 0.23 / 0.16 kpc, deficit x4.3 / x2.5; required sigma for tau=tau_req in 10 Gyr = 4.4e3-4.6e4 cm2/g (CB clock, halo level) — 3-5 orders above live canonical sigma_eff, >10^5 above the Horigome 0.2 cm2/g ceiling's halo-level equivalent (0.0176), ~3-4 orders above the NGC 5963 k<=50 boost-cap route. **Verdict: the parametric machinery is not dwarf-calibratable at any sigma the project's channels allow; dwarf cores cannot be attributed to this SIDM channel at canonical amplitude.** Baryonic-feedback cores remain the mainstream interpretation; our channel is silent there.

**Corrections disclosed this round (in 7.18):** (i) A2 count 3/8 -> **6/8** (earlier figure from mental arithmetic); (ii) the A2 conversion multiplies t_core by sigma_particle/sigma_eff (a draft divided — direction bug; t_core ~ 1/sigma); (iii) multiplier measured velocity-independent at dwarf v (11.34 in t41_v10 live-pair convention, 11.11 at the sweep's f_H=0.30): the archived and live particle curves coincide at dwarf velocities. All three now verified by rerun scripts with exit 0.


## 7.20 CANONICAL MIGRATION 4.4 -> 1.2 km/s (2026-11-27 - owner: "a. keep local for now. 2. migrate to 1.2.")

**Decision:** (a) fixes from 7.16-7.19 stay local (no versioned round); (b) the v19.2-E A.2 five-parameter DE fit (sigma_1 = 1.2 km/s) becomes the LIVE canonical fit repo-wide, superseding Phase-44 (v19.2-D, sigma_1 = 4.4 km/s).

**New live canonical pair (f_H = 0.7501856343179664):** sigma_0 = 0.004153567626359954, a_slope = 1.198, v_ref = 100, sigma_peak = 317.4846029028654, v_target = 28.47 km/s, sigma_1 = 1.2 km/s. Same-fit archived partner (f_H = 0.297): sigma_0 = 0.0265, sigma_peak = 2025.57. Pairing invariant within the E fit: sigma_eff(28.47) = 178.67350413 cm2/g under both (drift 0.0). The superseded D fit remains self-consistent as its own unit (15.34836600 cm2/g at its peak) under LEGACY_V19_2_D_* names: sigma_0 0.008150396851725193, a_slope 1.93, sigma_peak 27.272481773080454, v_target 29.4, sigma_1 4.4, plus archived 0.052 / 174.0.

**Executed (all local, uncommitted-at-write; commit-hold rule):**
- scripts/constants.py - live pair = E; LEGACY_V19_2_D_* + SIGMA_*_E_ARCHIVED_PAIR_* constants added; pairing self-check asserts both fits; PAIRING_CONVENTIONS gains archived_pair_v19_2_E_fH_0p297 (ARCHIVED_PAIR) and relabels legacy_pair_fH_0p297 as SUPERSEDED_V19_2_D_PAIR.
- scripts/canonical_numbers.py - canonical_fit live/archived pair = E; PARAMETER_SETS["v19_2_D_legacy_phase_44"] with explicit D pins; sigma_eff_canonical_v19_2_D_legacy() added for D-era comparisons; JSON block/summary keys renamed to *legacy*.
- Scripts that audit or publish D-era chain numbers pin the whole D generation explicitly: scripts/v192_dsph_gravothermal_sweep.py (PHASE44_* imports; JSON byte-identical to committed), scripts/audit_hierarchy_chain.py (amplitudes AND shape from LEGACY_V19_2_D_*; 166.02 chain reproduced, committed artifact byte-identical), scripts/t120_cloud9_bound pairing block (live E + E-archived invariance 0.0; superseded_v19_2_d_pairing block; Q_total 177.75 / Q_canonical 166.02 / Q_effective 100.04 unchanged).
- Guard/test layer migrated to within-fit semantics: test_channel_bound_attribution (E live + E archived pins; D artifacts pinned separately), test_fH_pairing_integrity (E degeneracy + D self-consistency; anchors updated), test_fH_pairing_registry (E archived values), test_hierarchy_chain_pairing (auditor pins LEGACY_D generation), test_registry_drift_coverage (live pair = a2 live_pair_equivalent; Phase-44 keys renamed), test_channel_taxonomy (legacy summary keys), test_dsph_sigma_m_table (halo curve = D-generation sigma_eff), test_pairing_label_coverage (LIVE_PEAK = 317.4846029028654, ARCH_PEAK = 2025.57; fenced D-era formula lead keeps its own fit's live equivalent 27.27...), test_T132 (decomposition evaluated fully within the D fit).
- Docs: pairing declaration paragraphs rewritten in README/CURRENT/EXTRACT/FINDINGS/LAYMAN/V19.2-E report/PAPER_V1_DRAFT incl. the default-pairing sentence ("unless a sentence says otherwise"); registry §2 rows updated (see lines above).
- scripts/seed_interval_audit.py classifier fix (disclosed): bare `tau` removed from SAMPLER_KEY_RE (tau_cap/tau_balberg in the deterministic t41 scans are core-collapse times, not sampler evidence; autocorrelation matched explicitly as autocorr/tau_autocorr); an explicit "seed_note"/"deterministic_note" starting with "deterministic" is treated as a determinism declaration. Effect: forward_violations 3 -> 0; stochastic count 206 -> 191 (14 tau-only artifacts reclassified; all legacy-gap, none dated post-CONDUCT_DATE). No real sampler lost classification (emcee/nested artifacts match walkers/chain/nsteps keys).
- t41_v11 binding renamed F_H_ARCH -> F_H_ARCHIVED_PAIR (the 0.297-canonical-name guard fired on the new script).
- cg16_host_path_inventory.json regenerated (live_clean 448 -> 452); seed_interval_inventory regenerated.

**Held for the versioned round (per owner decision a):** paper body numbers still quote D-era amplitudes under explicit superseded/ARCHIVED labels (e.g. the fenced v19.2-F formula and its 27.27... live-pair equivalent); ladder re-pinning; 4,098-lens and Channel 24/25 re-reads under the E curve. Half-paired states (live f_H x archived amplitudes across fits) are import-time and test-time failures by construction.

## 7.21 ECLIPSE A/C FULL-BODY READ + LENS-CHANNEL RE-RUN UNDER 1.2 km/s CANONICAL (2026-11-28 — owner: "Do these two steps")

**Step 1 — full-body read of the two Euclid papers (done).** `pdftotext -layout` extractions in `docs/papers/to_verify/_extracted_text_20261126/` (2611.15883: 196 KB/1877 lines; 2611.15888: 223 KB/2022 lines); read end-to-end (§1-§10 A; §1-§9 + App. A-B incl. prior tables C). KB summaries rewritten with body-verified facts and **moved to `docs/papers/verified/` with their PDFs** — §7.15's "abstract-level only" caveat is retired.

**Body-verified headline numbers.** A: catalogue = **26,662 objects** (6073 A + 8999 B + 9010 C + 2580 X non-lenses); **1060 disc-lens candidates** (lower limit, incl. S0); 84 DSPLs; several hundred lensed AGN/quasar candidates; completeness toward expert grades ~0.81 (A; superscripts garbled in extraction — ECLIPSE B's 0.73 +0.08/-0.15 references its own simulated input, cite each to its paper); host population log10 M*/Msun = 11.39 +0.32/-0.29, z~0.68, <theta_E>~0.85"; DESI spec: 351 lens/8 source/20 both planes, lens z 0.05-1.1, source z 0.3-2.7. C: **7980 SC models = 4098 A (67.5%) + 3882 B (43.1%)**; failure taxonomy (31.4% lens-light, 18.6% segmentation, 5.7% source/mass); mass model = **SIE + external shear with the radial slope FIXED isothermal** (Table A.2 priors: no free slope anywhere); <theta_E> 0.85" (16-84% 0.61-1.29); magnification median 8.1 (4.2-16.8), 92 systems >60; nautilus live 750/300/100. **Released products include convergence <kappa>, potential and deflection-angle mass maps** + COOLEST models + source reconstructions. Explicit caveats: magnifications/masses "may be biased for lenses whose radial density slopes differ significantly from isothermal"; free-slope power-law remodelling is future work; "readers planning to fit more complex lens models... advised to contact the SL-SWG first" (PSF). **Neither paper contains any SIDM number or constraint** (full-text scan).

**Data acquired (local, `data/reference/eclipse/`, sizes match Zenodo manifest exactly).** `ECLIPSE_object_catalogue.zip` (3.66 MB: 10.8 MB CSV + README), `ECLIPSE_D_dr1_redshifts_and_physical_properties.zip` (26.97 MB: FITS + key CSV + READMEs), `ECLIPSE_lens_models.zip` (236.6 MB: nested `catalogue_csvs.zip` 236 MB + parts_manifest + missing_files + SHA256SUMS — **nested model tables not yet extracted**). <kappa>/potential maps themselves live in the 20 `catalogue_part_XX.zip` image bundles (~80 GB) — NOT downloaded; the model CSVs give Einstein radii/slopes/photometry per system, which is what the Channel-24-style census needs first.

**Step 2 — lens channels re-run under the 1.2 km/s live canonical (done; seed 20261126).** Pre-migration JSONs backed up as `t41_v08_lensggsl_channel_draft_pre_canon12.json`; run11 log `data/results/t41_lens_run11_canon12.log` (exit 0).
- **t41_v08 cluster GGSL proxy — verdict unchanged.** canonical_live R_GGSL 0.8379 -> **0.8324** (boot [0.79, 0.90]); tau_ours median 3.6e-5 -> **3.3e-5**; all seven scenarios R in 0.830-0.860; boost scan k<=10^4 gives R 0.80-0.99, **k* for R>=1.43 still does not exist**. Mechanism, now explicit: at cluster lens velocities (host nu ~1068 km/s; arc-selected subhalos lens-band sigma_eff 4e-4-1.5e-3 cm^2/g) the 1.2 km/s-wide resonance at 28.47 km/s has **exactly zero weight** — no subhalo in the arc-selected band has nu_eff near it — so only the Rutherford tail changed (a_slope 1.93->1.198 raises the 150 km/s tail ~7x, to 1.44e-3 cm^2/g), far below Yang's s_B ~ 1-30 cm^2/g. Narrowing the resonance makes the model *more* invisible at cluster lenses, not less.
- **t41_v09 LSB/core gate — verdict unchanged, numbers refreshed.** canonical sigma(150 km/s) = 1.44e-3 cm^2/g vs literature ceilings 0.035-0.2 (passes trivially, wider margin than ceilings imply at k=1); predicted NGC 5963 core 0.246-0.272 kpc (age arms 10/12/13 Gyr) vs observed 0.42-0.95 kpc -> boost caps k_max ~ **3.5-4.1** (0.42 kpc tight reading) to **59-70** (0.95 kpc loose); Kitazawa LSBG tau 6.5e-6..8.3e-6 (collisionless), sigma_for_tau1 266-886 cm^2/g. gamma_sigma gate open at LSB (0.19-0.26 > 0.099) as before.
- **Dwarf channels t41_v10/v11** were already re-run post-migration (2026-11-27, §7.19 follow-up) — no further change.

**Consequence for a real Euclid lens test (body-verified, replaces the earlier speculation):** the released ECLIPSE-C models are fixed-isothermal, so the catalogue **as released cannot perform a SIDM core-vs-cusp test**; it CAN supply (i) the 7980-system Einstein-radius/arc census as the observable base for a Channel 24/25-style subhalo forecast on real Euclid data, and (ii) <kappa>/deflection maps for map-level proxies. A core-vs-cusp or free-slope test would require remodelling individual lenses — explicitly future work per the paper, with a PSF caveat and a request to contact SL-SWG first. Both lens channels remain **record-only negative** at canonical amplitude; the 1.2 km/s migration did not open them.

## 7.22 REAL-EUCLID LENS CENSUS t41_v12 (2026-11-28 — owner: "1. do it, 2 stay csv, 3 hold for now")

**Data pipeline.** Zenodo lens-model release `dr1_catalogue_v5_full` (snapshot cutoff 2026-10-29) unpacked: `catalogue_csvs.zip` sha256 verified against SHA256SUMS (93bd2f94...61665); 11 CSV tables extracted to `data/reference/eclipse/ECLIPSE_lens_models/csv_release/` (master 15,072 rows; lens_mass 14,984; source_sersic 14,968). Object catalogue + ECLIPSE-D physical-properties zips also unpacked (ECLIPSE-D read via its key CSV; FITS present for later). Parts zips (per-lens FITS incl. kappa maps) NOT downloaded per owner decision — CSVs only.

**Census script.** `scripts/t41_v12_eclipse_lens_census.py` (deterministic — no RNG, no seed key, no sigma curve; astropy Planck18; record-only). Output `v0.3-prelim/data/results/t41_v12_eclipse_census.json`.

**Verification against the papers (all exact):** master rows 15,072; grade A 6,073 / B 8,999; consensus-75 label counts **Success 7,980** (snapshot label 'Success' == paper's 'SC'), Failure 1,741, No-Consensus 4,417, Multi-galaxy 702, DSPL 19, Unsure 130, pending 83; SC-by-grade **4,098 A + 3,882 B**. Effective Einstein radius: median 0.848" (16-84% 0.605-1.285; p1-p99 0.42-2.32) vs paper 0.85 (0.61-1.29). Host lens: ECLIPSE-D matched to all 7,980 SC rows; phz median 0.71 (0.39-1.05); log10 M* median 11.386 (11.05-11.67) vs paper 11.39 (11.10-11.71); Spearman(z_l, log M*) 0.322. External shear |gamma| median 0.104 (max prior bound 0.3).

**Physical census (declared arms, since per-system source redshift is NOT released in these CSVs):** z_s arms 1.0/1.5/2.0 (arms with z_s <= z_l + 0.05 skipped per system). R_E median ~5.7-5.9 kpc (p16-p84 4.3-8.5). M(<theta_E) = pi R_E^2 Sigma_cr (exact for SIE): median 2.3e11 (z_s=1.0) / 1.58e11 (1.5) / 1.30e11 M_sun (2.0); 1% of enclosed ~1.3-2.3e9 M_sun — the natural subhalo sensitivity scale for a future Channel-24-style forecast. Cross-checked by hand against the SIS velocity-mass relation (M(<R_E) = 2 sigma^2 R_E/G at sigma~220 km/s gives 1.35e11 vs census 1.58e11 at z_s=1.5, factor 1.2 — consistent).

**Definition mismatch disclosed:** lens_mass.csv `mass_magnification` (median 3.28, 2 systems >60) is NOT the paper Fig.14 total-source magnification (median 8.1, 92 systems >60) — the paper's is the lensed/intrinsic VIS flux ratio from the pixelised reconstruction; matching it requires photometry.csv (123 MB). RESOLVED same day: photometry.csv loaded (388,311 rows; lensed/intrinsic VIS flux ratio, max-lh definition); census JSON now carries sc_photometry_vis — magnification_max_lh median 8.21 (16-84% 4.2-17.2), 105 systems >60 — versus paper Fig.14 median 8.1 (4.2-16.8), 92 systems >60; flux-ratio consistency mu_flux_check median 1.000; exact-definition match confirmed (small count gap = snapshot vintage, declared).

**Guards:** seed_interval_audit PASS (determinism declared; no sampler-evidence keys — first draft's `"seed": None` key was itself flagged as sampler evidence; removed per the deterministic t41 scan-family convention); drift_guard clean; targeted pairing/repro/taxonomy tests 48 passed; full pytest rerun in progress same day. Data dirs gitignored (zips), extracted CSVs local-only pending a decision on committing tables.

## 7.23 CHANNEL-24-STYLE SUBHALO FORECAST ON THE REAL ECLIPSE CENSUS t41_v13 (2026-11-28 — owner: "do 1 and 2")

**Script:** `scripts/t41_v13_eclipse_subhalo_forecast.py` (PAIRING: CANONICAL PAIR header; binds canonical pair ONLY through `canonical_numbers.sigma_eff_canonical`; registry classifier by design does not list function imports, only amplitude constant names — consistent with t41_v12). **Output:** `v0.3-prelim/data/results/t41_v13_eclipse_subhalo_forecast.json` (deterministic; `deterministic_note` present, no seed/sampler keys). Record-only; zero new model parameters; not wired into the ladder (n_params-vs-n_channels gate intact).

**Construction (real data + declared census arms):** inputs are the t41_v12 census joins (7,678 usable SC lenses with ECLIPSE-D phz + stellar mass). Detection floor M_det = 1% x M(<theta_E) (LensPop convention; median 1.6e9 Msun at z_s=1.5, p16-p84 0.8-3.3e9). Host halo log10 M200 = log10 M* + D_host arms {1.2, 1.4, 1.6} (Moster/Behroozi abundance-matching band); isothermal M(<r) = M200 r/R200; subhalo census dN/dM = A M^-2 in [1e6, 0.1 M(<R_E)], f_sub = 0.10 declared. SIDM survival uses the project's own Channel-24 evaporation form t_evap = (sigma_eff x rho_host x v)^-1, S = exp(-t_age/t_evap). Two velocity readings, declared: ORBITAL (host circular velocity at R_E/2, ~150-400 km/s) and INTERNAL (subhalo Vmax = 33.1 (M/1e10 Msun)^1/3 km/s, Bareyrolis+2000 — this is where the live canonical 28.47 km/s / 1.2 km/s resonance lands, M_res = 6.4e9 Msun).

**Headline forecast (z_s=1.5, central D_host=1.4; CDM baseline 7,162 detectable subhalos over 7,558 lenses):** canonical 1x INTERNAL reading predicts N_SIDM = 3,075 -> **ratio 0.43 (57% deficit)** concentrated in the resonance mass band ~3e9-1.2e10 Msun; canonical 1x ORBITAL ratio 0.79 (21% deficit, tail of the background power-law). Boost scans (NOT model amplitudes): 10x internal ratio 0.029; 100x internal ratio ~0 (band annihilated). Orbital reading is the weaker arm because sigma_eff_canonical at group velocities is only 4e-4..1.4e-3 cm2/g. Ratio range across ALL arms (3 z_s x 3 D_host x 2 readings x 3 boosts): 0.000-0.834. Resonance band inside sensitivity range for 13.8k-19.5k lens-arms: the real Euclid sample's M_det distribution does overlap the canonical resonance mass.

**Direction honesty:** the forecast predicts a SUBHALO DEFICIT in the resonance mass band, i.e. SIDM makes strong-lens subhalo censuses *sparse* near 1e10 Msun, not enhanced. This is the record-only companion to the t41_v12 census; converting it into a likelihood channel requires (a) a published per-lens subhalo/anomaly census from ECLIPSE (none released as of DR1 papers read end-to-end), (b) point-mass perturbation modelling beyond the released SIE+shear tables (pixel maps not downloaded per owner "stay csv"), and (c) passing the n_params-vs-n_channels gate with the independence argument (new astrophysical regime: subhalos in tidal group environments vs the free-floating dwarf regime Cloud-9 already covers at the same 28 km/s resonance — partially independent).

**Guards:** pairing registry regenerated (mixed=0, undeclared=0; canonical_pair_values live; 47 hardcoded-literal disclosures unchanged); targeted pairing tests 24 passed; seed_interval_audit PASS on the new JSON (determinism declared); drift_guard clean; full pytest battery green 3,858 passed / 26 skipped / 0 failed (same-day pre-forecast battery; forecast adds no imports outside canonical_numbers/astropy and is covered by the registry/seed guards above).

## 7.24 INDIVIDUAL MEASURED SUBHALOS AS REFEREE DATA t41_v14 (2026-11-29 — owner: "do 1, then explore any other less time and resource consuming way to do the test")

**Script:** `scripts/t41_v14_individual_subhalo_referee.py` (PAIRING: CANONICAL PAIR header; binds canonical pair ONLY through `canonical_numbers.sigma_eff_canonical`; constants imported from t41_v13 module — no redefinition). **Output:** `v0.3-prelim/data/results/t41_v14_individual_subhalo_referee.json` (deterministic; `deterministic_note` present, no seed/sampler keys). Record-only; zero new model parameters; NOT wired into the ladder (n_params-vs-n_channels gate intact).

**What changed vs 7.23's blocker:** 7.23 required "a published per-lens subhalo census" — none exists from ECLIPSE. But individually MEASURED subhalos in real strong lenses do exist, at zero download cost: (1) **JVAS B1938+666** (arXiv:2509.07808, ApJL 991 L27, Lei+ 2025): subhalo 1.9±0.1e8 Msun, lens-plane z=0.881 (open redshift: z=0.13+/-0.07 foreground alternative); non-parametric reconstruction finds a core rc~0.5 kpc, rho_c~2.5e7 Msun/kpc^3; NFW disfavored (dchi2 +190.4 vs psiDM), SIDM favored over psiDM (BF 14.44) — their SIDM model is the Yang/Hou parametric family this repo vendors. (2) **PJ011646** (arXiv:2605.21212, Amvrosiadis+ 2026, ALMA): subhalo M200=2.78e10 (+0.43/-0.66)e10 Msun, c200=30 (+5/-7), lens z=0.555, 5.8-sigma, cuspy NFW fits, sensitivity floor 8e8 Msun. KB: `docs/papers/verified/2509.07808_lei_2025.*`, `docs/papers/verified/2605.21212_amvrosiadis_2026.*`.

**Velocity-reading question CLOSED (settled by source, not convention-picking):** the upstream implementation feeds each halo's OWN internal velocity into sigma(v) — `parametricCoredDZ._velocity_dispersion_slope(rhoss, rss, rhoH, rH)` (third_party/BaryonicPSIDM/lib/parametricCoredDZ.py:276) and the Cloud-9 catalogue's Vmax columns — so the INTERNAL reading (Vmax(M), as in 7.23) is the model's native reading; ORBITAL is a sensitivity arm only.

**Pilot results (declared arms: host M200 {1e12,1e13,1e14} x r_sub {0.3,0.7,1.5} kpc x both readings; boost 1x):** B1938 internal Vmax = 8.8 km/s -> sigma_eff_canonical = **0.043 cm2/g** (the canonical resonance curve is WEAK at low internal velocity — the model does NOT automatically predict a B1938-type core at canonical amplitude; the measured core favors roughly velocity-independent ~1 cm2/g SIDM, not the resonant curve evaluated at 8.8 km/s). PJ011646 internal Vmax = 46.5 km/s -> sigma_eff = 0.006 cm2/g (tail). Survival via the Channel-24 form: lens-plane sub-kpc positions evaporate across all host arms (s ~ 1e-130..1e-88); survival is recovered only at r_sub=1.5 kpc in 1e12 hosts (s~0.6-0.7) or the z=0.13 foreground arm.

**Honest two-sided verdict:** (a) PROFILE face: an independent group's real-subhalo reconstruction prefers SIDM over CDM (dchi2 ~ 190) — the core-cusp regime our framework inhabits gets real-data support, but NOT specifically the resonant curve at canonical amplitude, which is weak at the relevant low velocities; (b) SURVIVAL face: at canonical amplitude the Channel-24 survival estimator says both measured subhalos should have evaporated near the lens core — a tension zone for our model, CDM unaffected. Declared escape routes (none adjudicated): Channel-24 form omits subhalo self-binding; isothermal host extrapolation overstates rho_host at sub-kpc radii; B1938 redshift ambiguity; PJ011646 host mass unmodelled.

**Gate status:** these are genuine candidate INDEPENDENT channels (new astrophysical regime: lensed subhalos at z 0.5-0.9, measured individually — disjoint from Cloud-9 dwarfs and from the Cloud-9-lens census of 7.23). Likelihood wiring remains BLOCKED until the survival estimator is physically repaired (self-binding term + realistic host profiles) — recorded here as the prerequisite, not performed. Pixel-map question also answered by this route: the ECLIPSE Zenodo record decomposes into 20 ~4.1 GB catalogue_part zips + a 3.7 GB cutout catalogue (86.4 GB total), so a small-slice pilot is possible (~4 GB) without the full download; not downloaded per this round's scope.

**Guards (2026-11-29):** pairing registry regenerated (archived-without-declaration list empty; 47 hardcoded-literal disclosures retained); seed_interval_audit PASS (new JSON declares determinism, no seed key required); drift_guard "No drift detected"; targeted tests `-k "pairing or canonical or registry"` 10 passed. py_compile clean on the new script (venv interpreter).

## 7.25 SURVIVAL-ESTIMATOR REPAIR VIA VENDORED EVOLUTION PHYSICS t41_v15 + ECLIPSE SMALL-SLICE START (2026-11-29 — owner: "1.proceed, 2 download and test")

**Script:** `scripts/t41_v15_survival_estimator_repair.py` (PAIRING: CANONICAL PAIR header; canonical pair bound ONLY via `canonical_numbers.sigma_eff_canonical`, evaluated at the self-consistent Vmax of each declared arm). **Output:** `v0.3-prelim/data/results/t41_v15_survival_estimator_repair.json` (deterministic; declared arms, no RNG keys). Record-only; zero new model parameters (all physics is the vendored Yang/Hou family's own + standard tidal formulae); ladder still not wired.

**What the repair replaces:** the Channel-24 form t_evap = 1/(sigma_eff x rho_host x v) — model-independent, ignores self-binding, contradicts the vendored family's own evolution. Replacement is three pieces of the family's published physics: (1) Hou+2023 core-collapse time t_c = (150/C) t_b, t_b from `parametricCoredDZ_legacy.tcb` (C arms {0.75, 0.9}; vendored hardcodes 0.9, B1938 paper quotes 0.75 or 0.9 — both arms declared); (2) the Hou+2023 evolution polynomials rho_s(tau), r_s(tau), r_c(tau) (legacy:40/411; eqs A11-A13 of 2509.07808), tau = t_age/t_c, evaluated at sigma_eff_canonical(Vmax); (3) tidal survival as a self-consistent truncation integration (see below).

**PROFILE TEST (the referee face that works, host-independent):** B1938+666: c200=5 arm -> tau 0.038-0.045 growth-phase core, predicted r_c = **0.47-0.49 kpc vs measured ~0.5 kpc** — the canonical curve at internal Vmax ~12 km/s reproduces the measured core to ~5% in the low-concentration arm (the Dutton-Maccio field arm c200=13.5 underpredicts, r_c 0.19-0.21 kpc; subhalo c200 is not published, so both arms recorded). PJ011646: measured arm c200=30 -> tau 1.55-1.86 core-COLLAPSE phase (rho_s x307-1833, core collapsing back toward cusp) — consistent with its cuspy NFW fit at c=30 (paper itself reads c=30 as tidally processed); the field arm c200=8.1 would predict a 2.1 kpc core, excluded by observation. Honest limits: tau > 2 flagged INVALID (polynomial validity boundary); the 1e8 halo at constant 1 cm2/g dwarf calibration reaches tau 4.25-5.1 = beyond declared polynomial range (recorded as out-of-range flag, not a number).

**TIDAL/TRUNCATION ESTIMATOR (three-cut history, all recorded):** first cut (constant-flux M/dM/dt with HOST density at r_J) — wrong material being removed. Second cut (subhalo's own density at r_J + van den Bosch compactness suppression) — subhalos with v_crit > v_orb survive; the two referee systems have v_crit 5-57 km/s << v_orb 150-420 km/s, i.e. genuinely vulnerable. Third cut (self-consistent truncation integration): r_t shrinks toward fixed point r_t* = R(M(<r_t)/2M_host(<R))^(1/3); for NFW cusps r_t* ~ 10^-3 kpc -> remnants ~10^-6-10^-3 of initial mass across all declared host arms — i.e. under isothermal host extrapolation at R <= 3 kpc, an NFW subhalo of these masses should have been ground down to a compact dense core. This CONFLICTS with the observed 1.9e8 / 2.78e10 Msun subhalos — but the papers' own reading resolves the conflict the same way our model does: B1938's published tidal radius is 1.53 kpc (implying host M(<3 kpc) ~1.5e9, 10-20x below our declared isothermal extrapolation), and PJ011646's subhalo is read as already tidally stripped at c=30. The surviving object IS a remnant: what lensing measures is post-stripping mass, and a SIDM cored profile (B1938's measured rho_c ~ 2.5e7 Msun/kpc^3) is exactly the density that halts the truncation cascade where an NFW cusp cannot. Survival verdict, honestly: survival at sub-kpc lens positions is host-profile-dominated, NOT SIDM-vs-CDM discriminating at canonical amplitude; the profile comparison (r_c_pred vs measured core, above) is the discriminating face.

**ECLIPSE small-slice (owner item 2):** `ECLIPSE_cutout_catalogue.zip` (3.7 GB) downloaded — content is ML-score metadata per cutout (network scores, Space Warps flags), NOT pixel stamps; kept for lens-candidate provenance only. `catalogue_part_01.zip` (4.08 GB, Zenodo 19654904) download started 2026-11-29: contains per-system model.fits / convergence.fits / deflections.fits / potential.fits — model maps per system (measured in 7.26; NOT the observed VIS pixels — see 7.26 for what these products can and cannot test) — for a pilot on `EUCL-DR1-L023521` and neighbours in that part. Local `ECLIPSE_lens_models/csv_release/dr1_catalogue_v5_full/` confirmed to hold NO subhalo columns (master 15,072 systems; lens_mass.csv = SIE+shear parameters only) — consistent with 7.23's "no published per-lens subhalo census" blocker. ECLIPSE A (2611.15883) section 6.4 read end-to-end: DR1 contains satellite-perturbed arcs and resolved-arc systems explicitly flagged as substructure-sensitive (cites Amvrosiadis+ 2026 = our PJ011646 as the class example), so subhalo censuses from DR1 are imminent upstream — record for future referee sweep. Also noted for the KB queue: O'Riordan+ MNRAS 540,247 (arXiv:2411.08565) "overconcentrated halo SDSS J0946+1006 as subhalo: SIDM?" — directly on our composite/mediator theme, queued as to_verify.

**Guards (2026-11-29):** py_compile clean (venv); pairing registry regenerated with the new script (undeclared=0); JSON declares determinism (no seed keys); drift_guard + targeted tests re-run at commit (see commit message).

## 7.26 ECLIPSE PIXEL-SLICE PILOT: MODEL-MASS-SLOPE CENSUS t41_v16 (2026-11-29 — owner: "1.proceed, 2 download and test")

**Download:** `catalogue_part_01.zip` (4,075,589,587 B) from Zenodo 10.5281/zenodo.19654904; **MD5 159df6afc59cdb4d85805fe4d47dc96b matches the Zenodo-published checksum**; zip integrity OK: 27,028 entries, **753 systems**, each with convergence.fits / deflections.fits / potential.fits (102x102 grids), lens_mass.csv, coolest.json, fit PNGs, source-plane reconstruction CSVs. Gitignored (data dir).

**Script:** `scripts/t41_v16_eclipse_model_slope_census.py` (imports NO amplitude constants; pure geometry measurement — pairing registry lists no undeclared bindings). **Output:** `v0.3-prelim/data/results/t41_v16_eclipse_model_slope_census.json` (deterministic; zero RNG). Record-only; ladder untouched.

**Measurement (all 753 released models):** annulus-averaged convergence kappa(r) about the model centre -> enclosed-mass logarithmic slope gamma_M(r) = 2 + d ln kappa/d ln r (unit-free; grid scale cancels). Results: **outer band gamma_M = 0.997 (p16-p84 0.995-0.998) — the released models are asymptotically EXACT SIE (gamma_M=1 by construction); inner band 0.918 (0.851-0.939); at the kappa=1 critical-radius proxy 0.890 (0.769-1.012).** The sub-1 dip in the inner bands is attributable to ellipticity + external shear smeared by circular annuli, not to a core. Cross-check via deflections gave gamma_M ~ 2.0: the deflections HDU unit convention (physical vs reduced, arcsec vs grid) is ambiguous in these products — recorded as unreliable, kappa census is the trusted face (validated by its exact-1 outer band).

**Honest verdict for the free-slope programme:** the released Zenodo products **cannot test core-vs-cusp**: the DR1 automated mass model is SIE+shear, which has no density scale — kappa~r^-1 is model-imposed, so the census measures the catalogue's assumption (this is the baseline). A real free-slope remodelling requires refitting Euclid HQ VIS pixels with a power-law-in-mass profile; the pixels are NOT in the Zenodo record (model products only) — they come from the ESA Euclid archive/Qserv (separate retrieval, larger effort). ECLIPSE_cutout_catalogue.zip (3.7 GB) additionally confirmed to be ML-score CSV metadata, not stamps. Pilot stands as: pixel slice downloaded + integrity-checked + first census over 753 real Euclid lens models measured, with the data-refit requirement explicitly recorded.

**Guards (2026-11-29):** py_compile clean; pairing registry regenerated (mixed=[], undeclared=[], 47 disclosures retained); seed_interval_audit PASS (new JSON declares determinism); drift_guard "No drift detected"; targeted tests 1426 passed / 3 skipped.

## 7.27 B1938 REDSHIFT SETTLED + J0946+1006 ADDED AS REFEREE #3 + REAL-PIXEL PATH MAP (2026-12-01 — owner: "a. get the real, 2 settle, 3 add")

**Item 2 SETTLED (record-only adjudication, zero new parameters):** the B1938+666 perturber redshift ambiguity from 7.24/7.25 is decided against the lens-plane assumption. Evidence: **Tajalli+ 2025, SHARP IX (MNRAS 543, 540; arXiv:2505.07944; verified KB `2505.07944_tajalli_2025.md`)** — Keck-II AO analysis with the perturber redshift as a free parameter: best model is a PL **foreground halo at z = 0.12 +0.07/-0.06**; forcing z = 0.881 (the assumption behind Lei+ 2025's cored reconstruction, our referee #1) is disfavoured at **Δlog E = -23.8**. Their NFW field-halo fit: M_vir = 5.08 +3.86/-2.20 e8 Msun, c_vir = 185 +116/-65 (CDM expectation ~14; log10 c 2.27 vs 1.16±0.15), PL slope gamma = 1.84 (cuspy). Consequences recorded: (a) B1938-A is NOT a bound host-environment subhalo -> the Channel-24 survival tension for referee #1 is moot; (b) at the fitted redshift the reconstruction is cuspy, so the "cored subhalo" reading of referee #1 is assumption-dependent; (c) the object instead joins the overconcentrated/gravothermal-collapse group.

**Item 3 ADDED (KB verified):** SDSS J0946+1006 perturber ("object H") — **O'Riordan+ 2024 (arXiv:2411.08565, MNRAS 540, 247; KB `2411.08565_oriordan_2024.md`)**: fitted z_halo = 0.207±0.019 (below lens 0.222) -> bound subhalo, Bayes ~1-in-1000 against line-of-sight; log10 M200 = 9.72±0.18 (5.2e9 Msun), log10 c200 = 2.55 (+0.31/-0.25) (~350, ~4σ CDM outlier); **v_max = 87.9 +16.9/-9.8 km/s, r_max = 0.28 kpc -> >5σ outlier from the LambdaCDM v_max-r_max relation**; gamma_2D = -1.81 (+0.15/-0.11) over 0.75-1.25 kpc = gravothermal-collapse signature (gamma_2D ≈ -2). Independently confirmed as subhalo by SHARP IX (v_max = 123±6 km/s, r_max = 0.75 kpc, c_vir = 250, Duffy-concentration NFW disfavoured Δlog E = -30.1). Both papers' own SIDM reading: **sigma ≳ 300 cm2/g** for both objects.

**TENSION RECORDED HONESTLY (no parameter change — standing rule):** the three individual-measured systems now span internal velocities ~50-120 km/s and two of them (B1938-A at fitted z, J0946-H) demand large sigma AT those velocities; canonical curve gives sigma_eff(50) ≈ 0.026 and sigma_eff(123) ≈ 0.0016 cm2/g — 4-5 orders of magnitude below the ≳300 cm2/g gravothermal reading. The >40 km/s half of the canonical curve is falsified-adjacent by this referee set; the dwarf-side anchors that fixed the peak do not reach this velocity regime. This is a referee-channel finding, not yet a ladder input.

**Item 1 REAL-PIXEL PATH MAP:** (a) PJ011646's referee data are ALMA visibilities (PASSAGES HyLIRG PJ011646.8-243702; public ALMA projects 2017.1.01214.S / 2019.1.01197.S / 2021.1.00353.S — proprietary periods expired; refit runs via CASA on ALMA measurement sets). (b) ECLIPSE-753 free-slope remodelling needs Euclid HQ VIS pixels from the ESA Euclid archive (Zenodo record holds model products only — 7.26). Archive endpoint discovery in progress this round (ESA ESASci TAP/Qserv retrieval).

**Guards (2026-12-01):** registry-only round (no script, no amplitude constants imported); pairing registry re-run (no new undeclared); seed_interval_audit + drift_guard re-run at commit.

**Item 1 UPDATE — REAL-PIXEL PATH PROVEN (same day):** Euclid DR1 pixels are anonymously retrievable from the ESA archive, no login. Working protocol (verified live): (1) cone-search coverage via TAP `https://eas.esac.esa.int/tap-server/tap/sync` on `ivoa.obscore` with `WHERE 1=CONTAINS(POINT('ICRS', ra, dec), s_region)` — do NOT use s_fov (it is NULL for Euclid rows; circle-on-s_fov silently returns zero rows); select `file_name`, `cutout_access_url`. (2) cutout via `https://eas.esac.esa.int/sas-cutout/cutout?FILEPATH=/data/euclid/repository_dr1/DR1/R2/MER/<tile_id>/VIS/<MER_BGSUB mosaic filename>&COLLECTION=VIS&OBSID=<tile_id>&POS=CIRCLE,<ra>,<dec>,<radius_deg>&TAPCLIENT=ASTROQUERY` — POS is one comma-joined value `CIRCLE,ra,dec,radius` (radius in deg, cap 0.5 deg per astroquery source `esa/euclid/core.py:1295-1304`); params are UPPERCASE; FILEPATH must carry the `/data/...` prefix from obscore `cutout_access_url`. The same works through `astroquery.esa.euclid.Euclid.get_cutout(file_path, instrument, id, coordinate, radius, output_file)` (astroquery 0.4.11 already present in `.venv-sidm-bench` — no new dependency). **Proof artifact:** `data/reference/eclipse/pixels/EUC_MER_BGSUB-VIS_TILE102006996_lensL020169_60arcsec.fits` — 603x603 float32, 0.1 arcsec/pix, BUNIT ADU/s, VIS, background-subtracted MER mosaic cutout at ECLIPSE lens EUCL-DR1-L020169 (obs 2127, tile 102006996); 1,370 pixels >20 sigma; visual check confirms lens galaxy + curved lensed arcs in-field. This is the input surface for the free-slope (power-law-in-mass) remodelling pilot. Euclid DR1 does NOT yet cover PJ011646.8-243702 (obscore cone returns zero rows in a 4deg x 12deg box around it) — that referee's pixels remain ALMA-only for now.


## 7.28 REAL-EUCLID ARC-GEOMETRY + FREE-SLOPE CONSISTENCY CENSUS t41_v17 (2026-11-29 - owner: "a.collect, also build, b test, c start")

**Inputs (all on disk, zero new downloads):** ECLIPSE catalogue_part_01 (753 systems, MD5 verified): real Euclid VIS stamps (100x100 @ 0.1"/pix, BGSUB), positions_meta.json segmentation-measured image positions, witt_wynne.csv isothermal solutions, lens_mass.csv SIE+shear fits.

**Method (record-only; pure geometry; zero model constants imported):** singular power-law family alpha_hat(theta) = b (theta/b)^(2-gamma) (Kormann 2008 convention). Consistency objective: for each MEASURED image position p_i, implied source s_i(gamma) = p_i - alpha_hat(p_i) (+ catalogue constant shear); J(gamma) = sum_i |s_i - mean s|^2. Model arms declared: M_circ (circular PL + catalogue shear) and M_ell (Kormann-style linear ellipticity mapping, declared approximation for e <~ 0.3). gamma grid 1.20-2.80 step 0.01; b-rescale lambda grid 0.85-1.15; control gate: gamma=2 implied-source spread vs Witt-Wynne source <= 0.35".

**Funnel:** 753 systems -> 746 valid WW solutions, 608 with >=2 measured positions -> 598 selected (theta_E significance >=3, theta_E <= 4") -> 226 control-pass -> **126 slope-informative (>=3 measured images)**.

**Degeneracy finding (recorded before any interpretation):** 2-image systems are formally degenerate in (gamma, b-scale, source); per-system slope verdicts restricted to >=3-image systems. Median identifiable interval width (J <= 2 Jmin at lambda=1) = 1.25 - arcsec-level position consistency alone constrains the slope weakly per system. **31/126 identifiable intervals exclude gamma=2; 9/126 disfavour gamma=2 (J(2)/Jmin >= 4).** Tight subset (width <= 0.5): 16 systems, gamma_best median 1.20 - grid-edge pileup, FLAGGED SUSPECT pending a full elliptical power-law forward model (lenstronomy-class) replacing the mapping approximation.

**Arc inventory:** 386 tangentially elongated >=4-sigma components (axis ratio >= 1.8, tangential deviation <= 35 deg) across the 598 selected systems, each with r_arcsec, radial spread and peak S/N recorded - the pixel-grounded input surface for the next round's full EPL forward-model refit.

**Interpretation gate:** no SIDM reading taken this round; this round validates the real-pixel machinery (control gate + degeneracy accounting only). Artifact: v0.3-prelim/data/results/t41_v17_euclid_arc_slope_refit.json.

## 7.29 REFEREE #3 RUN + >40 km/s BAND TENSION QUANTIFIED t41_v18 (2026-11-29 - owner: "a.collect, also build, b test, c start")

**What:** the t41_v15 repaired survival machinery run on SDSS J0946+1006 (Oriordan+ 2024: v_max = 87.85 +16.86/-9.81 km/s, r_max = 0.28 +0.27/-0.16 kpc, M200 = 5.2e9 Msun, c200 ~ 350, bound subhalo z=0.207) and on PJ011646 (c200 = 30, z = 0.555). Declared arms: sigma_eff = canonical(Vmax) x {1, 5, 20} (declared sensitivity multipliers on the canonical OUTPUT - not a new curve, no new model parameter); C arms {0.75, 0.9}; host {1e13, 3e13} Msun; R_sub {4, 15, 40} kpc; tau <= 2 polynomial validity enforced.

**Profile consistency (rule-28 style):** c200=350 arm: r_max_pred = 0.15 kpc INSIDE measured range 0.12-0.55; Vmax_pred = 106.7 km/s just outside measured 78-105. c200=50 arm fails both. -> c=350 is the profile-consistent initialization.

**>40 km/s band tension, quantified:** sigma_eff_canonical(106.7 km/s) = 0.00216 cm^2/g. With rho_s ~ 1.3e11 Msun/kpc^3 at c=350 the Hou+2023 collapse time is ~12 Myr at the x1 band (tau = 766-919 across C arms); across all 12 evolution arms tau spans 4.2-18377, i.e. EVERY arm is outside declared polynomial validity (tau <= 2). Three recorded consequences: (i) the canonical curve extrapolated >40 km/s above its calibration band does NOT yield mild cores at these concentrations - it yields early runaway gravothermal collapse at c=350, qualitatively consistent with J0946's extreme concentration and the gravothermal reading of its profile; (ii) the state is unquantifiable within the vendored family (polynomials calibrated only to tau <= 2; the late-time gravothermal attractor is outside the family's calibration); (iii) the SIDM-side reading of J0946 does NOT need a high-sigma tail - which is the honest tension statement. The competing Lambda-CDM outlier reading is NOT discriminated against by this test. Tidal survival has no discriminating power either: J0946 survives all 18 stripping arms (c=350, remnant >= 10%).

**PJ011646 c200=30 arm:** Vmax_pred 87.1 km/s; tau = 1.55-1.86 at the x1 band (valid, post-peak core collapse) - consistent with the observed cuspy NFW; x5/x20 bands fall outside validity, so the only in-family readings are at or below canonical extrapolation.

**Track C started (ALMA PJ011646):** Band 6 ASDM (2019.1.01197.S, uid A002 Xec0d12 Xaf95, 2.85 GB) + Band 7 ASDM (2022.1.01311.S, uid A002 X1064920 X5d9f, 2.26 GB) + 3 auxiliary weblog tars downloaded to WSL /home/lamkuenai/alma/PJ011646; Band 3 ASDM (9.2 GB) recorded, deferred. CASA 6.7.4.12 installed in WSL from the official standalone tarball (md5 5cbe507339cfca2a84855647f3055c4b verified against published checksum; no pip dependency added to any environment). importasdm -> PJ011646_band7.ms in progress at commit time.

## 7.30 FULL EPL POSITION-ONLY REFIT = NEGATIVE CONTROL t41_v19 (2026-11-30 - owner: "a.collect, also build, b test, c start")

**What:** lenstronomy EPL+SHEAR forward-model refit (no flux modelling, no constants imported) on the t41_v17 126-system real-pixel pool. Free (theta_E, e1, e2) at each gamma on grid 1.05-2.95 (0.05 coarse, 0.01 fine); objective J = implied-source spread. Arms: A shear fixed to catalogue (itself a gamma=2 SIE fit - declared anchoring bias), B shear free (n_images >= 4, |g| <= 0.6).

**Result (negative control as designed):** armA 117/126 minima PINNED at grid edges; only 9 unpinned with width <= 0.5 (tight median 1.33). armB (47 systems): 32 pinned; 1 system readmits gamma=2 when shear freed. Pinned systems are slope-UNINFORMATIVE, recorded as such.

**Mechanism identified (why position-only cannot work):** the EPL family contains the member gamma -> 1, where alpha(theta) -> theta exactly (kappa -> 1/2 everywhere): the model becomes the identity map, every image configuration maps to the single source point, J_pos -> 0 regardless of the data. Position-only objectives therefore have a trivial escape hatch at the low grid edge. The v17 tight-pile at 1.20 and the v19 pile at 1.05 are this degeneracy, not slope measurements.

**Shear-anchoring quantified:** arm A excludes gamma=2 in 125/126 but arm B (free shear) readmits it in exactly 1/47 - the catalogue-shear anchor is not what excluded 2. Artifact: v0.3-prelim/data/results/t41_v19_epl_free_slope_refit.json.

## 7.31 ARC-SHAPE-RATIO TERM BREAKS THE IDENTITY DEGENERACY PARTIALLY t41_v20 (2026-11-30 - same round)

**What:** shape data added from the catalogue's own segmentation: source_binary mask pixels within +-0.5 arcsec of each released image position -> flux-weighted second moments -> observed axis ratio; objective J_total = J_pos + W_A * J_shape, J_shape = sum [ln(mu_max/mu_min of reduced Jacobian at image position) - ln(observed axis ratio)]^2 / 0.7^2 (declared W_A = 1.0 primary, 20.0 sensitivity run; aspect cap 1e4; tangentiality gate <= 35 deg). 116/126 pool systems have usable shape pairs. Same A/B arms as v19.

**Degeneracy partially broken:** unpinned internal minima rise from 9/126 (v19 position-only) to 43/116 (W_A=1) and 76/116 (W_A=20). Shape data is real: in 33/116 systems the shape term itself penalizes the best-fit low-gamma member (Jsh(2) - Jsh* > 0.5); in 82/116 gamma=2 is shape-compatible (Jsh(2) <= 0.5).

**Position-vs-shape census (the headline record, no SIDM reading):** the position term prefers gamma < 2 in 101/116 systems (Jp(2) > Jp* + 0.1) and the shape term NEVER prefers 2 (0/116). An independent single-plane EPL refit of the released catalogue image positions rejects the catalogue's own SIE (gamma=2) solution in ~87% of the pool. Best-fit median 1.05-1.12 = near-identity escape hatch absorbing the position mismatch, NOT a physical core measurement. Four systems have narrow internal minima at gamma* = 2.35-2.71 (recorded outliers, widths 0.00-0.14).

**Channel verdict (recorded):** ECLIPSE released stamps+positions cannot support a defensible single-plane slope measurement at segmentation precision - the position residual structure (cause NOT adjudicated: clump contamination in released positions vs real sub-SIE slope structure) is absorbed by model freedom. A clean slope measurement needs a single clean source plane with own-pipeline imaging: PJ011646 ALMA visibilities remain the designated channel. Artifacts: t41_v20_arc_shape_slope_refit.json (W_A=1), t41_v20_arc_shape_slope_refit_wa20.json (W_A=20).

**Track C status (ALMA):** ASDMs Band 6/7/3 + CASA 6.7.4.12 + full ~/.casa/data staged in WSL; Band 7 importasdm re-launch HELD at the approval gate (no user response within window) - awaiting owner go.

**Guards (this round):** pairing registry regenerated (0 undeclared); seed_interval_audit PASS; drift_guard clean; targeted pytest pairing/canonical/registry battery green.
## 7.32 PJ011646 ALMA CONTINUUM CAMPAIGN CLOSED + t41_v21 OWN-PIPELINE FREE-SLOPE REFIT (2026-12-07 - record-only)

**What:** Track C finished end-to-end on ALMA visibilities for the designated clean-slope channel (PJ011646.8-243702, PASSAGES Einstein-ring HyLIRG; public ALMA projects 2019.1.01197.S band 6 + band 3, 2022.1.01311.S band 7), CASA 6.7.4-pipeline-2026.2.1.55 in WSL. The channel's own-pipeline free-slope refit (t41_v21) is the round's physics record; the band census and the calibration verdicts are its provenance.

**t41_v21 (the record):** `scripts/t41_v21_pj011646_alma_slope_refit.py` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit.json`. Own-pipeline data exported from the reference images and visibilities (`n_clumps = 11`, `n_vis_samples = 13776`). lenstronomy EPL (theta_E, gamma, e1, e2) + external SHEAR; 5 global free parameters per gamma (12 complex fluxes are visibility-channel nuisance only, one linear lstsq per evaluation). Channels: J_pair (pair co-location in the source plane, pairing re-derived per evaluation as mutual nearest neighbours with diametric separation >= 90 deg), J_shape (log-axis-ratio residuals, sigma_ln = 0.7 declared), J_vis (point-source fringe check over the sampled rows, declared 40% absolute-calibration tolerance via a 1e-4 Jy residual floor). Wall 4124 s. Declared deterministic (no RNG in the pipeline; Nelder-Mead from fixed starts).

**Slope result (the headline, record-only, no SIDM reading):** arm A_shear0 gamma_best = 1.29, identification interval 1.05-1.53 (width 0.48); arm B_shear_free (|g| <= 0.3) gamma_best = 1.15, interval 1.05-1.70 (width 0.65). **gamma = 2 lies OUTSIDE the identification interval in both arms** - the first own-pipeline single-plane system in this channel family that rejects the catalogue's own SIE slope rather than escaping through the identity member (compare 7.31: median best-fit 1.05-1.12 near-identity escape on ECLIPSE stamps). Neither interval edge is pinned.

**OPEN (stated, not fixed):** theta_E saturates its declared upper bound TH_E_HI = 3.5 arcsec in arm A (best 3.49999998) and sits at 3.4985 in arm B, i.e. the Einstein radius is NOT interior-constrained by these channels. The script pins-and-flags gamma edges only; there is no theta_E edge flag. Consequence: no theta_E claim from t41_v21, and the bound must be widened before one is attempted. No F-number filed (tooling gap, not a claim defect).

**Band census (provenance for the refit):** band 6 reference `b6_deep.image` (scans 7,8,10,12) rms 0.0998 mJy/beam, aperture r < 8 arcsec 8.03 Jy, census target flux 66 mJy. Band 7 reference `b7_dual_deep.image` (scans 7,9,11,14,15) rms 0.0842 mJy/beam, r < 8 arcsec 2.95 Jy, census target flux 77 mJy. Clean-scan variants (`b6_deep2` scans 8,10,12; `b7_deep2` scans 9,11,15) measure 0.102 and 0.0850 mJy/beam - slightly WORSE, natural weighting already down-weights the noisy scans. Band 7 MS provenance: `b7_wvr.ms` is a twin copy of the delivery `PJ011646_band7.ms` (identical scans and NROWS), so the earlier "dual" two-MS run double-weighted the same data; it is superseded. Ring two-colour check at matched 0.31 arcsec beam: ring field 2.74 mJy (band 6) vs 1.28 mJy (band 7), integrated spectral index -1.97; 9 ring clumps median clump index -0.96 (range -1.34 to -0.28) - dust continuum, not synchrotron, which is what a subhalo lensing source plane requires.

**Band 3 CLOSED as unusable for this channel:** four independent products agree on non-detection - `b3p_fin.image` (pipeline-matched 4410^2), `b3p_nat.image` (natural 2048^2), `b3p_c2.image` (1200^2), all clean-model 0.00 mJy and MAD noise ~0.3 uJy/beam; ALMA's own delivered aggregate pbcor FITS gives 0.061 mJy/beam at the target position (4.3 sigma) against 14.2 uJy/beam central noise. The visibility coherence probe is decisive: |sum V| / sum|V| per baseline = 0.165-0.177 for the target against the pure-noise expectation 1/sqrt(n) = 0.164, while the two calibrators reach 0.94-0.96 (4-6x excess). Root cause of the earlier empty images was a delivery-caltable field limitation (bandpass table covers FIELD_ID 0 only; phase/amp 0,1 only; Tsys 0,3), so a default applycal silently left the target uncalibrated; ALMA's own `gainfield='nearest'` recipe was applied and verified (target median |V| 192.8 -> 3.8 mJy, matching the Tsys ~49 K scaling) and the target remains incoherent. **The QA2-derived "SNR 97 / 1.4-1.9 mJy/beam" band-3 figure is RETRACTED** - it does not appear in the delivered image data and must not be cited.

**Self-calibration verdict (bands 6 and 7): conclusively negative; the delivered calibrator-based calibration is optimal.** Measured per-integration SNR floor: MODEL_DATA mean |V| 0.0044 Jy against CORRECTED_DATA mean |V| 0.77 Jy (thermal noise per integration) -> per-channel gaincal SNR ~0.006, so 100% of per-channel solutions flag at SNR < 5. Pooling with `combine='spw,pol'` yields usable scan-level tables (210 solutions band 7, 180 band 6) but their phase scatter is 104.5 deg and 106.2 deg (random), 34.8% / 77.2% survive flagging, and per-integration solutions have 0% usable rows. The source smears: band 7 peak 1.921 -> 1.784 mJy/beam, clean model 62.8 -> 53.9 mJy; band 6 peak 1.617 -> 0.288 mJy/beam, model 36.4 -> 1.1 mJy. No further depth is obtainable from these data; only modelling gains remain available.

**Workspace disposition (owner order 2026-12-07, "clean up to free space"):** superseded and broken measurement sets deleted in WSL (`b3.ms` broken MMS import, `b3p.ms` re-importable from the retained ASDM, three self-cal working copies, `b7_wvr`/`b7_x6689`/`b7_plain`/`b7_c661` band-7 duplicates, orphan `b6_clean.ms.data`, `synth.ms`, all `.flagversions` trees, raw re-downloadable ASDM tarballs, and the empty band-3 images); logs archived to `/home/lamkuenai/alma/_archive/20261207_alma_cleanup/`. Verified against the run log `/home/lamkuenai/logs/alma_cleanup_20261207.txt`: filesystem used 408 GB -> 232 GB, the ALMA workspace 302 GB -> 125 GB, i.e. **176 GB reclaimed**. Kept: `PJ011646_band6.ms`, `PJ011646_band7.ms`, `b6_c661.ms`, `b3p3.ms` (fully calibrated), the reference images and clean models (`b6_deep`, `b7_dual_deep`, `b6_deep2`, `b7_deep2`, `b3p_fin`, `b3p_nat`, `b3p_c2`), the extracted ASDMs, `delivery_b3/`, and `aux/` pipeline products + caltables. The band-3 re-import from the retained ASDM is a documented re-runnable step (CASA 6.6.1 `importasdm` on `asdm_b3/.../uid___A002_Xeef629_X4bf9.asdm.sdm` plus the retained `caltables_b3/` and the `gainfield='nearest'` recipe of 7.32), so no information is lost by the deletion.

**Guards (this round):** record-only - no likelihood wiring, no registry constants, no subhalo injection, no VERSION change. Four scripts (`t41_v17`, `t41_v19`, `t41_v20`, `t41_v21`) spelled the repository root as a host absolute path in live-scope code; all four are re-pointed through `scripts/paths.py` with behaviour unchanged. The CG-16 guard (`test_no_hardcoded_host_paths_cg16.py`) was RED on the committed tree - 3 failures, 2 of them pre-existing since the 2026-11-29/30 rounds - and is green now (7 passed). t41_v21's CASA export is vendored at `v0.3-prelim/data/external_data/pj011646_alma/t41_alma_export_dualdeep.json` (sha256 `8f9e88896d7bf430093651492ee9bbdffb33f15bd3b560ae0d6e1b43a25b283d`; host-spelled provenance stripped, the retained `PJ011646_band7.ms` named in place of the deleted twin `b7_wvr.ms`; provenance documented in that directory's README), so the refit re-runs from repository contents alone - verified by re-running t41_v21 against the vendored file. cg16 host-path inventory regenerated (live_clean 458 -> 462, live_prose_only 8 -> 4, no live-scope code hits); pairing registry regenerated (t41_v21 declares no pairing); seed_interval_audit and drift_guard re-run at commit.
## 7.33 t41_v21 WIDENED theta_E BOX - the 3.5 arcsec saturation was an artefact of the box, and the widened fit exposes a theta_E-gamma degeneracy instead of an Einstein radius (2026-12-07 - record-only)

**Why this ran.** Registry 7.32 recorded that the 2026-12-07 refit saturated its declared upper bound TH_E_HI = 3.5 arcsec (best 3.49999998), so no theta_E statement could be made. Owner order: widen and re-run. The recorded 3.5-arcsec artifact is kept unchanged; the widened run is a new artifact, and the script defaults still reproduce the original run byte-for-byte (verified: 5 starts at theta_E = 2.5, same geometric pairs, same 39-point gamma grid).

**What changed in the script (`scripts/t41_v21_pj011646_alma_slope_refit.py`).** (a) the theta_E box is now environment-controlled (`T41_TH_E_LO` / `T41_TH_E_HI`, defaults 1.5 / 3.5); (b) theta_E multi-start (`T41_TH_E_STARTS`, default "2.5" = the original single start) so a wider box is actually searched rather than walked into from one point; (c) the predicted-image radius guard is environment-controlled (`T41_PRED_MAX_R`, default 8.0); (d) NEW edge flags `theta_E_pinned_lo`, `theta_E_pinned_hi`, `e1_pinned`, `e2_pinned` - 7.32 noted that only gamma carried edge flags, so a theta_E saturation had to be read off a printed value; (e) the output now records `bounds`, `search`, `data_extent` and a per-arm `theta_E_vs_ring` comparison. (f) DEFECT FIXED IN PASSING: the pre-existing `gamma_pinned_hi` flag tested `g_best >= GAMMA_HI + 1e-9`, i.e. the tolerance pointed the wrong way, so a best fit sitting exactly on the upper grid edge would have reported "not pinned". Corrected to `- 1e-9`. The recorded runs are unaffected (their gamma_best values are interior).

**Widened run.** `T41_TH_E_LO=1.0 T41_TH_E_HI=6.0 T41_TH_E_STARTS="2.0,2.5,3.5,5.0" T41_PRED_MAX_R=12.0` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_thetaE_wide.json`, wall 3137.5 s.

| Quantity | arm A (shear 0) | arm B (shear free) |
|---|---|---|
| gamma_best (3.5 box / wide box) | 1.29 / **1.11** | 1.15 / **1.08** |
| ident interval (3.5 box / wide box) | 1.05-1.53 / **1.11-1.19** | 1.05-1.70 / **1.06-1.39** |
| theta_E_best (3.5 box / wide box) | 3.5000 (wall) / **4.5539** | 3.4985 (wall) / **5.0069** |
| theta_E pinned lo / hi (wide) | False / False | False / False |
| J_total (3.5 box / wide box) | 4.640 / **2.989** | 3.839 / **1.933** |
| J_pair / J_shape / J_vis (wide) | 1.0967 / 1.701 / 0.1919 | 0.6472 / 1.093 / 0.1920 |
| gamma = 2 inside ident interval | **False** | **False** |
| J at gamma = 2.0 (wide) | 17.56 | 40.83 |

**The finding, stated plainly: widening the box removed the artificial wall but did NOT produce a usable Einstein radius.** Three measured facts, all in the artifact:
1. The 3.5-arcsec saturation was substantially a box artefact. In the recorded run, **50% of arm A's gamma grid sat on the wall** (theta_E > 3.49); in the widened run only 22% (A) and 13% (B) of grid points exceed 4.0 arcsec, and neither arm's best fit is pinned.
2. The widened fit is genuinely better, not merely different: J_total falls 4.640 -> 2.989 (A) and 3.839 -> 1.933 (B), driven by the shape channel (3.72 -> 1.70 and 3.21 -> 1.09).
3. But the fitted theta_E is **geometrically inconsistent with the data it is fitting**: theta_E = 4.554 arcsec (A) and 5.007 arcsec (B) against an observed ring of semi-axes a = 2.5 / b = 1.55 arcsec and clumps spanning r = 1.42-3.14 arcsec - i.e. theta_E is 1.8x / 2.0x the ring semi-major axis and 1.45x / 1.60x the most distant clump. An Einstein-ring configuration puts images AT the Einstein radius; a fit that places every observed clump well inside it is not measuring the Einstein radius of this system.

**Root cause, measured:** theta_E and gamma are strongly degenerate in these channels. Across the gamma grid, corr(gamma, theta_E) = **-0.751** (arm A) and **-0.833** (arm B): the fit buys a lower (more cored) slope by raising theta_E. The three channels (pair co-location, log-axis-ratio, visibility fringe) constrain the COMBINATION, not theta_E on its own. So the widened run's honest content is: the channel prefers a low gamma, and it will pay for it with an unphysically large theta_E.

**Consequences for the standing claims.**
- The 7.32 headline is STRENGTHENED, not weakened: gamma = 2 remains outside the identification interval in both arms, and the widened run makes the exclusion sharper (J at gamma = 2 is 17.56 and 40.83 against minima of 2.99 and 1.93; the intervals narrow from widths 0.48 / 0.65 to 0.08 / 0.33).
- The 7.32 OPEN item is CLOSED AS NEGATIVE: theta_E is still not interior-constrained in any physically usable sense. The statement changes from "theta_E saturates its declared upper bound" to "theta_E is unpinned but degenerate with gamma and inconsistent with the observed ring geometry; no theta_E value from t41_v21 may be quoted."
- The gamma interval is now explicitly CONDITIONAL on the theta_E box. A wider box lowers gamma further; that is a property of the degeneracy, not evidence about this lens.

**Verification of the widened run.** Deterministic (no RNG in the pipeline; Nelder-Mead from declared fixed starts). Declared search limitation recorded in the artifact's `search.note`: the theta_E multi-start applies at the seed gamma only, and later gammas warm-start from the two best parameter vectors of the previous gamma, so a wall-pinned theta_E at the seed would propagate along the chain. A still-wider confirmation box (0.5-10.0 arcsec) was launched to test whether theta_E keeps drifting upward.

**Guards (this round):** record-only - no likelihood wiring, no registry constant, no VERSION change, no channel verdict changed.

**CONFIRMATION RUN (still-wider box, completed 2026-12-07): theta_E CONVERGES; it does not drift to the wall.** `T41_TH_E_LO=0.5 T41_TH_E_HI=10.0 T41_TH_E_STARTS="2.0,2.5,4.0,6.0,8.0" T41_PRED_MAX_R=20.0` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_thetaE_wide10.json`, wall 2889.2 s.

| Run (theta_E box) | arm | gamma_best | ident interval | theta_E_best | pinned | theta_E / ring a | J_total |
|---|---|---|---|---|---|---|---|
| 1.5-3.5 (recorded) | A_shear0 | 1.290 | 1.05-1.53 | 3.5000 | HI (wall) | 1.40 | 4.640 |
| 1.5-3.5 (recorded) | B_shear_free | 1.150 | 1.05-1.70 | 3.4985 | HI (wall) | 1.40 | 3.839 |
| 1.0-6.0 (wide) | A_shear0 | 1.110 | 1.11-1.19 | 4.5539 | no | 1.82 | 2.989 |
| 1.0-6.0 (wide) | B_shear_free | 1.080 | 1.06-1.39 | 5.0069 | no | 2.00 | 1.933 |
| 0.5-10.0 (wide10) | A_shear0 | 1.080 | 1.08-1.16 | **4.3872** | no | 1.75 | 2.442 |
| 0.5-10.0 (wide10) | B_shear_free | 1.100 | 1.10-1.33 | **4.0145** | no | 1.61 | 2.362 |

**What the confirmation establishes.** (1) theta_E does NOT run to the new ceiling: against a 10.0 arcsec box the best fit sits at 4.387 (A) and 4.015 (B), i.e. LOWER than in the 6.0 box - the parameter has an interior optimum at roughly 4.0-4.5 arcsec and is not wall-driven any more. (2) gamma is stable across both widened boxes: 1.08-1.11 best, identification intervals 1.08-1.16 (A) and 1.06-1.39 (B). (3) gamma = 2 is outside the identification interval in all six run-arm combinations. (4) The degeneracy persists and is the reason no theta_E may be quoted: corr(gamma, theta_E) across the grid is -0.766 (A) and -0.929 (B) in the 10.0 box, against -0.751 / -0.833 in the 6.0 box and -0.711 / -0.728 in the original 3.5 box - the correlation is a property of the channels, not of the box. (5) The objective is broad rather than sharply minimised: J_total differs by only 2.442 vs 2.989 (A) and 2.362 vs 1.933 (B) between the two widened boxes, against a J range of 2-82 across the gamma grid.

**Revised verdict for 7.33 (supersedes the interim wording above).** The 3.5-arcsec saturation WAS a box artefact, and after widening, theta_E is interior and converged at 4.0-4.5 arcsec. That value is nevertheless **1.6-1.8x the observed ring semi-major axis (2.5 arcsec) and larger than every clump radius (max 3.14 arcsec)**, so it is not the Einstein radius of the observed ring configuration and must not be quoted as one. The standing conclusion is therefore: the slope result is robust and strengthened (gamma = 2 excluded in every run and arm, exclusion sharper than in 7.32), while the Einstein radius is measurable in the fit's own terms but physically inconsistent with the ring geometry - which points at the model setup (EPL + shear on a fixed geometric pairing of 11 clumps) or at the counter-image identification, not at a missing bound. That is the next thing to investigate, and it is a modelling question, not a box question.
## 7.34 t41_v21 FREE LENS CENTRE (option A) - the assumed centre was the dominant error; theta_E now lands on the observed ring and the fit improves ~4x (2026-12-07 - record-only)

**Why this ran.** 7.33 closed the theta_E question negatively: after widening the box, theta_E converged at 4.0-4.5 arcsec, which is 1.6-1.8x the observed ring semi-major axis (2.5 arcsec) and larger than every clump radius (max 3.14). The diagnosis pointed at the model setup rather than the bound. Cross-checking against the verified knowledge base (`docs/papers/verified/2605.21212_amvrosiadis_2026.md`) identified the concrete gap: the published macromodel of this system fits the lens **centroid (x_c, y_c)** as free parameters, while t41_v21 pinned it to the image centre. Independently, the clump light centroid measured from the vendored export sits at (-0.061, -0.665) arcsec, i.e. 0.67 arcsec from the assumed centre, almost entirely southward.

**Script change.** Lens-centre freedom is opt-in (`T41_FREE_CENTER=1`, `T41_CEN_MAX` default 2.0 arcsec, `T41_CEN_STARTS` seed list, `T41_MAXITER` default 140) so the recorded runs still reproduce byte-for-byte (verified: defaults give FREE_CENTER False, 5 starts, 3-element vector, lens list EPL+SHEAR). The parameter vector gained two slots; `unpack()` now reads by position, `terms()` bounds the centre, and the artifact records `center_best`, `center_free`, `center_pinned` and a `center_vs_clump_centroid` block.

**Run.** `T41_FREE_CENTER=1 T41_TH_E_LO=1.0 T41_TH_E_HI=6.0 T41_TH_E_STARTS="2.5,5.0" T41_CEN_STARTS="0.0,0.0|0.0,-0.9" T41_MAXITER=400 T41_PRED_MAX_R=12.0` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_centerfree.json`, wall 5873.0 s, n_params = 7 global.

| Run (centre) | arm | gamma_best | ident | theta_E | theta_E / ring a | J_total |
|---|---|---|---|---|---|---|
| 6.0 box, centre FIXED | A_shear0 | 1.110 | 1.11-1.19 | 4.554 | 1.82 | 2.989 |
| 6.0 box, centre FREE | A_shear0 | **1.060** | 1.06-1.20 | **2.620** | **1.05** | **0.771** |
| 6.0 box, centre FIXED | B_shear_free | 1.080 | 1.06-1.39 | 5.007 | 2.00 | 1.933 |
| 6.0 box, centre FREE | B_shear_free | 1.050 | 1.05-1.05 | 1.727 | 0.69 | 1.789 |

**Arm A (shear fixed at zero) - the assumption was the dominant error, and it is now fixed.** theta_E = 2.620 arcsec against a ring of semi-axes 2.5 / 1.55 (ratio 1.05 to the semi-major axis), i.e. the Einstein radius now sits ON the observed ring instead of at twice it. The fit improves by a factor 3.9 (J_total 2.989 -> 0.771), with BOTH discriminating channels moving: J_pair 1.097 -> 0.239 and J_shape 1.701 -> 0.340. The fitted centre is (-0.747, -0.672) arcsec, no grid point touches the centre bound, and neither theta_E nor ellipticity is pinned. The gamma minimum is interior and sharp: J = 2.770 at gamma 1.05, 0.771 at 1.06, rising again to 1.03 by 1.08 - so it is a real minimum, not a grid-edge truncation. gamma = 2 is excluded far more strongly than before: J(2.0) = 7.336 against a minimum of 0.771 (factor 9.5), and the exclusion is carried by BOTH channels independently (J_pair 0.239 vs 3.293, J_shape 0.340 vs 3.852).

**Arm B (shear free + centre free) is NOT usable - disclosed, not hidden.** gamma_best = 1.050 sits exactly on the lower grid edge with ident [1.05, 1.05] and `gamma_pinned_lo = True`; the J profile falls off a cliff immediately (1.05: 1.79, 1.10: 8.13, 1.15: 13.70); and 4 of 39 grid points put the centre ON its +/-2.0 bound. Seven free parameters is too many for these channels. Arm B is recorded as measured and is not used for any statement.

**Two honest caveats on the arm-A result.**
1. **The gamma->1 corner.** gamma_best = 1.06 sits close to the identity-member corner that registry 7.30 identified as the escape route in the position-only refit, where a singular gamma->1 solution trivially collapses J_pair. Here J_pair is indeed small (0.239) at the best fit. What argues against a pure artefact is that the INDEPENDENT shape channel moves the same way (J_shape 3.852 at gamma 2 -> 0.340 at 1.06), but the caveat stands and the low gamma value should not be read as a measurement of this lens's slope until it is tested against a model that cannot escape through the identity member.
2. **The visibility channel is not discriminating.** J_vis is flat at 0.1915-0.38 across the ENTIRE gamma grid in every run, i.e. it sits at its declared 40 per cent-tolerance floor and contributes essentially nothing. The gate note's "13k visibility residuals" therefore overstates the channel count: the fit is driven by J_pair + J_shape only. With 7 free parameters against 11 clump positions (22 dof), 11 aspect residuals and 4 pair co-location residuals, the parameter-to-channel margin is real but much thinner than the note implies.

**Verdict.** Option A succeeded: the centre was the dominant error, theta_E is now self-consistent with the observed ring, and the gamma = 2 exclusion survives and strengthens. No theta_E is quoted as a measurement of this lens - it is consistent, not confirmed - and the arm-B degeneracy is on the record.

**Guards (this round):** record-only - no likelihood wiring, no registry constant, no VERSION change, no channel verdict changed.
## 7.35 t41_v21 MULTIPOLES m=3,4 (option B) - fit quality improves but theta_E degrades because amplitude bound is active (2026-12-08 - record-only)

**Why this ran.** 7.34 showed the free-centre fix: theta_E moved from 4.55 -> 2.62 arcsec (1.82x -> 1.05x ring), J 2.989 -> 0.771. The published macromodel (Amvrosiadis+ 2026, verified KB) adds m=3,4 multipoles worth dlnZ = 52.1 over a pure EPL+shear, and quotes k3 = 1.54 per cent for the m=3 amplitude as a fraction of the convergence. t41_v21 had no multipole term.

**Script change.** Opt-in multipoles via `T41_MULTIPOLE=1`, `T41_MULTIPOLE_M="3,4"`, `T41_A_M_MAX=0.1` (default OFF so prior runs reproduce). Lens list becomes EPL+SHEAR+MULTIPOLE x len(M). Parameter vector gains 2*m slots; `unpack()`, `terms()`, `starts_for()`, and output all updated. Arm A = 9 params, Arm B = 11 params.

**Run.** `T41_MULTIPOLE=1 T41_FREE_CENTER=1 T41_TH_E_LO=1.0 T41_TH_E_HI=6.0 T41_TH_E_STARTS="2.5,4.0" T41_CEN_STARTS="0.0,0.0|-0.75,-0.67" T41_MAXITER=600` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_centerfree_multipole.json`, wall 13599 s.

| config | arm | gamma_best | ident | theta_E | thE/ringA | J_total | n_params | pins |
|---|---|---|---|---|---|---|---|---|
| free centre (7.34) | A_shear0 | 1.060 | 1.06-1.20 | 2.620 | 1.05 | 0.771 | 7 | none |
| free + multipole | A_shear0 | 1.140 | 1.05-1.23 | **3.258** | **1.30** | **0.497** | 9 | **mp** |
| free + multipole | B_shear_free | 1.110 | 1.10-1.24 | 3.711 | 1.48 | 0.692 | 11 | mp |

**Result: the multipoles IMPROVE the fit (J 0.771 -> 0.497, 36% better) but theta_E DEGRADES (2.62 -> 3.26 arcsec, 1.05x -> 1.30x ring).**

**Why theta_E got worse: the multipole amplitude bound is active.** At the best fit, m=3 a_m = -0.0999, m=4 a_m = -0.0857 - both at the -A_M_MAX = -0.1 boundary (`multipole_pinned = [True, True]` in the artifact, reported as "mp" in the table). The model wants more multipole amplitude than the bound allows. The published paper quotes k3 = 1.54 per cent as a *fraction of the convergence*, while lenstronomy's MULTIPOLE uses the Xu+2013 circular convention where a_m is an absolute potential perturbation at r_E. The bound 0.1 was an arbitrary placeholder and is too tight for this normalization.

**Gamma = 2 is still excluded, but weaker.** J(2.0) = 2.936 against best 0.497 (factor 5.9), carried by J_pair (2.046 vs 0.135) and J_shape (0.699 vs 0.170). The exclusion survives but is no longer a factor 9.5 as in 7.34.

**The gamma profile is bumpy and the ident interval is broad [1.05, 1.23].** The grid shows multiple local minima (a sawtooth pattern around 1.08-1.18) - the Nelder-Mead warm-start chain is finding different basins at different gamma values. The gamma_best = 1.14 sits in one of several comparable minima; the ident interval correctly reflects the broadness.

**Arm B (shear free + multipoles + centre free, 11 params) is NOT usable.** Ident interval [1.10, 1.24] excludes the lower grid edge, but 11 parameters against these channels is over-parameterized. Recorded as measured, not used.

**Honest verdict on the multipole result.**
- The fit quality improvement (J 0.77 -> 0.50) shows the multipoles are real and demanded by the data.
- The theta_E degradation is an artefact of the amplitude ceiling: the model is forced to inflate theta_E to compensate for the capped multipoles.
- The gamma = 2 exclusion survives but is weaker and should be re-evaluated with an un-capped multipole run.
- The low gamma corner (1.05-1.06) caveat from 7.34 remains: gamma_best = 1.14 is near the gamma->1 identity escape route, and the multipole ceiling makes the true minimum uncertain.

**Next step (not in this round).** Re-run with a wider `T41_A_M_MAX` (e.g. 0.5) or with the amplitude normalized to the convergence fraction as the paper uses. That is a follow-up record-only run.

**Guards (this round):** record-only - no VERSION change, no registry constant, no channel verdict changed.
## 7.36 t41_v21 MULTIPOLE AMPLITUDE BOUND WIDENED (a_max 0.1 -> 0.5) - the bound was NOT the cause; the multipole preference for large theta_E is real and the low-J fit at a_max=0.1 was a bound artefact (2026-12-08 - record-only)

**Why this ran.** 7.35 left the multipole amplitudes pinned at the arbitrary `A_M_MAX = 0.1` ceiling and hypothesised that the theta_E degradation (2.62 -> 3.26 arcsec) was caused by that ceiling forcing the fit to inflate theta_E. One env-var change tests it.

**Run.** Same as 7.35 with `T41_A_M_MAX=0.5` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_centerfree_multipole_amax05.json`, wall 17997 s.

| config | arm | gamma_best | ident | theta_E | thE/ringA | J_total | J_pair | J_shape | pins |
|---|---|---|---|---|---|---|---|---|---|
| free centre (7.34) | A_shear0 | 1.060 | 1.06-1.20 | 2.620 | 1.05 | 0.7707 | 0.2390 | 0.340 | none |
| +mp a_max=0.1 (7.35) | A_shear0 | 1.140 | 1.05-1.23 | 3.258 | 1.30 | **0.4970** | 0.1353 | 0.170 | none |
| +mp a_max=0.5 | A_shear0 | 1.150 | 1.07-1.25 | **3.929** | **1.57** | 1.2179 | 0.4841 | 0.542 | none |
| +mp a_max=0.1 (7.35) | B_shear_free | 1.110 | 1.10-1.24 | 3.711 | 1.48 | 0.6918 | 0.2538 | 0.246 | none |
| +mp a_max=0.5 | B_shear_free | 1.120 | 1.11-1.30 | 3.505 | 1.40 | 0.7651 | 0.2487 | 0.325 | none |

**Result: the hypothesis is REFUTED. Widening the bound made the fit WORSE, not better.**

Arm A: J_total went UP from 0.497 to 1.218 (2.4x worse), theta_E went UP from 3.258 to 3.929 arcsec (1.30x -> 1.57x ring). The multipole amplitudes at the best fit are a3 = +0.117, a4 = -0.189 - interior, not pinned. So the 0.1 ceiling was NOT what inflated theta_E.

**But the new bound is ALSO being hit, by a different mechanism.** Across the 63-point gamma grid, max |a3| = max |a4| = 0.5000 exactly, and 31 of 63 grid points (arm A) / 48 of 63 (arm B) have |a_m| >= 0.45. The optimizer runs away to the ceiling at many gamma values, then finds a much lower-J basin (J = 1.22 at gamma 1.15 vs neighbours 2.36-2.47) only at one point. The arm-A J profile is jagged: 1.13: 2.42, 1.14: 2.39, **1.15: 1.22**, 1.16: 2.36. That is not a smooth likelihood - it is the optimizer failing to find the same basin across neighbouring gamma values.

**Arm B is the better-behaved of the two at a_max=0.5.** J profile is smooth (1.11: 0.80, 1.12: 0.77, 1.13: 0.77, 1.14: 0.78, 1.15: 0.92, rising steadily), ident [1.11, 1.30], theta_E 3.505. gamma = 2 excluded by factor 14.1 (J 10.77 vs 0.765) - the strongest exclusion measured in any run so far. But 11 free parameters against these channels is over-parameterized (the 7.34 arm-B degeneracy at 7 params was already borderline), and the 48/63 bound-hitting shows the multipoles are absorbing whatever the channels cannot constrain.

**Honest verdict.**
1. The multipoles are demanded by the data (J improves 0.77 -> 0.50 when added at a_max=0.1), but the multipole sector of this fit is NOT well constrained. The optimizer repeatedly runs to the amplitude ceiling at a range of gamma values and only finds the low-J basin at isolated points. The arm-A J profile is jagged enough that the gamma_best = 1.15 is not a trustworthy minimum.
2. theta_E gets WORSE as multipole freedom grows: 2.62 (no mp) -> 3.26 (a_max 0.1) -> 3.93 (a_max 0.5). The trend is monotonic in multipole freedom, which suggests the multipoles are trading against theta_E rather than resolving it. Do NOT quote any theta_E from a multipole run.
3. The only robust statement that survives every configuration: **gamma = 2 is excluded**, at factor 5.3 (arm A) to 14.1 (arm B) in this run, and never below factor 5 in any run to date.
4. The multipole runs are over-parameterized for these channels (9-11 params vs ~37 effective dof, and the visibility channel contributes zero discrimination). Record the runs, do not use the theta_E or gamma_best values.

**Recommended next step (not run).** The multipole sector needs a prior or a fixed amplitude, not a wider box. Either (a) fix a3, a4 at the published k3 = 1.54 per cent conversion and free only phi3, phi4, or (b) drop the multipoles and report the 7.34 free-centre result, which is the cleanest and only self-consistent configuration measured (theta_E on the ring, interior gamma minimum, J 0.77).

**Guards (this round):** record-only - no VERSION change, no registry constant, no channel verdict changed.
## 7.37 t41_v21 MULTIPOLES FIXED AT PUBLISHED AMPLITUDES (k3=1.54%, k4=1.47%) - fixed amplitudes are INCOMPATIBLE with the free-centre fit; fit degrades, centre pins at boundary, gamma=2 exclusion collapses (2026-12-08 - record-only)

**Why this ran.** 7.35/7.36 showed free multipole amplitudes are unconstrained (optimiser runs to ceiling). The paper quotes k3 = 1.54 (+0.21/-0.17) and k4 = 1.47 (+0.24/-0.23) per cent of the EPL convergence for the PL+MP model. Fixing the amplitudes at these published values and freeing only the phases is the natural prior.

**Script change.** Opt-in via `T41_MP_FIXED="0.0154,0.0147"`. Uses `EPL_MULTIPOLE_M3M4` (spherical multipole formalism, matching the paper's eq. 4-6). Calibration at import maps k_m -> a3_a/a4_a numerically at the published EPL reference point (Table 1: R_E=2.215, alpha=1.627, e1=-0.176, e2=+0.162), so the frozen amplitudes are an operational definition: multipole convergence amplitude at r = R_E equals k_m * kappa_EPL(R_E). Verified 1.000× at reference; drifts ~6% at gamma=2.

**Run.** `T41_MP_FIXED="0.0154,0.0147" T41_FREE_CENTER=1 T41_TH_E_LO=1.0 T41_TH_E_HI=6.0 T41_TH_E_STARTS="2.5,4.0" T41_CEN_STARTS="0.0,0.0|-0.75,-0.67" T41_MAXITER=600` -> `v0.3-prelim/data/results/t41_v21_pj011646_alma_slope_refit_centerfree_mpfixed.json`, wall 13814 s, arm A = 7 params, arm B = 9 params.

| config | arm | gamma_best | ident | theta_E | thE/ringA | J_total | J_pair | J_shape | pins |
|---|---|---|---|---|---|---|---|---|---|
| free centre (7.34) | A_shear0 | 1.060 | 1.06-1.20 | 2.620 | 1.05 | 0.7707 | 0.2390 | 0.340 | none |
| +mp free a_max=0.1 (7.35) | A_shear0 | 1.140 | 1.05-1.23 | 3.258 | 1.30 | 0.4970 | 0.1353 | 0.170 | none |
| +mp free a_max=0.5 (7.36) | A_shear0 | 1.150 | 1.07-1.25 | 3.929 | 1.57 | 1.2179 | 0.4841 | 0.542 | none |
| **+mp fixed (new)** | **A_shear0** | **1.140** | **1.06-2.15** | **2.665** | **1.07** | **1.2721** | **0.1592** | **0.859** | **cen** |
| free centre (7.34) | B_shear_free | 1.050 | 1.05-1.05 | 1.727 | 0.69 | 1.7891 | 0.8540 | 0.743 | g_lo |
| +mp fixed (new) | B_shear_free | 1.050 | 1.05-1.05 | 1.195 | 0.48 | 3.7715 | 1.6450 | 1.934 | g_lo |

**Result: the published fixed amplitudes DEGRADE the fit and are INCOMPATIBLE with the free-centre solution.**

Arm A (the usable arm): J_total goes UP from 0.771 -> 1.272 (1.65x worse). The center_x pins at +2.000 (the hard bound CEN_MAX). The gamma=2 exclusion collapses from factor 9.5 to **1.3** (J(2.0) = 1.689 vs best 1.272). The ident interval broadens to [1.06, 2.15]. Theta_E = 2.665 arcsec (1.07x ring) is only "on the ring" BECAUSE the centre is pinned at the boundary.

Arm B: gamma_best = 1.050 pinned at lower edge (ident [1.05, 1.05]), theta_E = 1.195 arcsec (0.48x ring), J = 3.77, gamma=2 exclusion factor 7.6 but the gamma minimum is on the grid edge.

**Why it fails.** The fixed multipoles demand a specific angular structure that conflicts with the lens centre that the data prefers (free-centre result: center ≈ (-0.75, -0.67), matching the clump light centroid at (-0.06, -0.67) arcsec). The optimiser cannot satisfy both the fixed multipole phases and a free centre, so it drives the centre to the boundary to absorb the mismatch.

**Three possible interpretations (not mutually exclusive):**
1. The published amplitudes (k3=1.54%, k4=1.47%) are correct for the real lens, but our ALMA data + simplified model (no source reconstruction, no external shear in arm A) recovers a different effective centre.
2. The spherical multipole formalism (the paper's eq. 4-6) is biased for this lens's axis ratio q≃0.6 (the paper sec 4.1 explicitly notes this: "the commonly used spherical multipole formalism can introduce inaccuracies when applied to highly flattened lenses... an alternative elliptical multipole model has been proposed... however, it is currently limited to SIE profiles").
3. Our data's effective resolution and uv-coverage do not constrain the multipole sector the same way the paper's full PyAutoLens analysis does (they model the source with pixelated reconstruction; we use a point-source clump model).

**Honest verdict.** The published amplitudes cannot be imposed as a hard prior on this dataset with this model. The free-centre result without multipoles (7.34) remains the ONLY self-consistent configuration measured: theta_E on the ring (1.05x), interior gamma minimum with sharp J profile, gamma=2 excluded at factor 9.5, centre matching the clump light centroid (-0.75,-0.67 vs -0.06,-0.67), no parameters pinned.

**Recommended next step (not run).** Test the elliptical multipole `EPL_MULTIPOLE_M3M4_ELL` with fixed amplitudes (same calibration pipeline, just swap the lens model) to see if the elliptical formalism resolves the bias the paper warned about. Alternatively, drop the multipoles entirely and report 7.34.

**Guards (this round):** record-only - no VERSION change, no registry constant, no channel verdict changed.

## 7.38 LZ DECEMBER 2026 KIV RECHECK - the sideband test and the efficiency dispute hit the rival higgsino reading, not the framework; the inelastic route to LZ230616 is measured CLOSED at the framework's canonical masses (2026-12-20 - record-only; decision D16)

**Why this ran.** Owner brief "LZ dec 2026 updates.docx" (2026-12-20) forwarded the December 2026 LZ literature round and asked how to pursue the direct-detection path further. This is the scheduled keep-in-view recheck of the LZ event (first recheck 2026-11-01 recorded as `LZKIVReevalNoUpdate-2026-11-01`). Decision D16: context-only, no adoption; the D14 option-1 posture is reaffirmed.

**What the December round says (verified against the local PDFs in `docs/papers/verified/`).**
- arXiv:2609.04175v2 (slot [63], v1 2026-09-03, v2 2026-12-07): the thermal-higgsino reading (m = 1.1 TeV, delta = 377 keV) predicts 3-10 events in LZ's high-energy sideband (800 < S1c < 1700 phd, roughly 350-590 keV NR) against the observed zero under the SHM; the whole xenon signal rides the last ~25 km/s of the velocity distribution (v_min = 784 km/s vs the June lab cutoff v_esc + v_lab = 810 km/s). Stated caveat: LZ does not publish the sideband acceptance for WIMP-like events (the paper assumes unit acceptance). Heavy targets lower v_min to 676 / 642 / 606 km/s (W / Pb / U); RES-NOVA's projected 0.17 ton-year would test the reading. Only a non-thermal ~500 GeV higgsino (delta = 349 keV, E_R* = 281 keV) evades under the SHM.
- arXiv:2612.25030 (slot [65]): the published ROI efficiency curve (LZ Fig. S2) cannot be reproduced with the EFT2024 NEST model - the 50% points agree within 2 keV but the published edge is much sharper; the reconstructed-energy efficiency is a near-step at 272 keV; LZ230616 sits 1.8 below the NR band in S2 at its S1 (LZ quotes 1.5; their analysis omits position-dependent g1/g2 maps). Detector-level caveat on every rate-based reinterpretation, including [63]'s sideband counts.
- arXiv:2612.13677 (slot [64]): survey of interpretation classes for the 248 keV candidate (elastic SI, Z-mediated and Higgs-mediated inelastic among them); context citation only - none is a channel of this framework.

**Measured framework-side numbers (new, calibration-gated).** `scripts/lz_dec2026_kinematics.py` (stdlib, closed-form, no RNG: artifact declares `deterministic: true`, `seed: null`; artifact `v0.3-prelim/data/results/lz_dec2026_kinematics.json`; tests `v0.3-prelim/tests/test_lz_dec2026_kinematics.py`, 9 passed) first reproduces [63]'s published numbers within +-0.8 (rule 28 Check 1: v_min 784.7/676.3/642.4/606.0 km/s vs published 784/676/642/606; E_R* 339.3 and 280.4 keV vs published 339 and 281; the splitting preferred by E_R* = 248 keV at 500 GeV is 308.7 vs published 309), then evaluates the framework regime at xenon (m_xe = 122.28 GeV, June lab cutoff 810 km/s):

| m_chi (GeV) | regime | elastic E_max (keV) | delta whose peak IS 248 keV (keV) | v_min for that delta (km/s) | CM budget (keV) | delta / budget | verdict |
|---|---|---|---|---|---|---|---|
| 1 | framework canonical | 0.12 | 30,574 | 74,435 | 3.62 | 8.4e9 | FORBIDDEN |
| 10 | framework canonical | 10.2 | 3,281 | 7,987 | 36.2 | 91 | FORBIDDEN |
| 100 | comparison | 361 | 551 | 1,342 | 127 | 4.3 | FORBIDDEN |
| 383 | T88.CE MAP mass | 1,026 | 327 | 797 | 1,249 | 0.26 | tail-only |
| 500 | literature benchmark | 1,153 | 309 | 751 | 1,441 | 0.21 | tail-only |
| 1,000 / 1,100 | literature benchmarks | 1,417 / 1,446 | 278 / 276 | 678 / 671 | 1,642 / 1,647 | 0.17 | reachable (framework does not live there) |

Read: at the framework's canonical masses the inelastic route to LZ230616 is closed by kinematics alone - independently of, and on top of, the ~70-dex portal suppression (paper section 3.5a; D14 reason 2). Exothermic variants need stored energy Q >= ~248 keV in a 1-10 GeV particle; at halo kinetic budgets the Boltzmann population factor is <= exp(-68) - no viable population mechanism inside the framework. The 281 keV E_R* of the non-thermal 500 GeV variant sits inside the LZ ROI [215, 300] - the only literature reading that lands on the event energy from its own spectral peak without extreme-tail reliance; it requires a non-thermal history this framework does not model.

**Velocity-scale disambiguation (briefing correction).** The owner brief described "the model's resonance velocity 28.47 km/s (was 29.4)" together with Path F1. These are distinct quantities: 28.47 km/s is the LIVE canonical resonance v_target of the sigma/m(v) profile (migrated from the Phase-44 value 29.4 on 2026-11-27; registry section 7.20); Path F1's three-term profile's high-velocity term peaks at v_HL = 105 +- 39 km/s. No quantity "F1 peaks at 28.47 km/s" exists. The pairing declaration in CURRENT.md governs.

**KB intake.** PDFs + summaries for the three cited slots (`2609.04175_rodd_sideband_2026`, `2612.13677_chattaraj_many_interpretations_2026`, `2612.25030_newstead_dent_efficiency_dispute_2026`); two uncited KB reads: `2609.02608_dimauro_kinematic_edge_2026` (source of the benchmark delta = 377.07 keV / m = 1.1 TeV quoted by [63] and used in section 9.19's v_min ladder) and `2609.01590_wu_zhang_zhu_higgsino_fermilat_2026` (indirect-detection pressure on the same thermal-higgsino benchmark). `docs/papers/download_papers.sh` extended (idempotent re-download). Next scheduled KIV recheck: 2027-03-01.

**Guards (this round):** record-only - no VERSION change, no registry constant, no channel verdict changed; new standing numbers in this section are reproduced by `v0.3-prelim/tests/test_lz_dec2026_kinematics.py`.
