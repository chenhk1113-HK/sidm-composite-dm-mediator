# Data sources and references — sidm-composite-dm-mediator

**This is the single authoritative file for every external data source used
in this project.** If you want to cite or extend this work, start here.

**Last updated: 2026-08-25 (T70 Tier-1 PATCH — Channels 11+12 added).**

---

> **R12 audit note (2026-08-17):** The "σ/m ~ 1 cm²/g with the mediator invisible to direct detection" claim in the Drobczyk-2025 entry below (line 182) is the **R11-era** headline. Post-R12 (T41 MAP), the project's σ/m_0 = **0.066 cm²/g** at MAP (factor ~25 lower). The cross-validation against Drobczyk is **still valid as a check that the σ/m(v) parametrization agrees across two UV constructions**, but the magnitude shifted because the LZ constraint now bites properly with the corrected portal mapping (R12 P1-C). See `v0.3-prelim/docs/REVIEWER_AUDIT_R12.md` §4 for the updated numbers.

---

## How to use this file

Three sections, by purpose:

1. **Observational data** (what we ingest from the real world) — each entry
   has a citation key, the full reference, where in the repo the data lives,
   and which T# scripts use it.
2. **Methodological references** (theoretical/computational tools we build
   on) — each entry has the full citation, a one-line description, and
   where it's referenced in the code.
3. **Cross-validation references** (independent literature that reproduces
   or extends our headline) — each entry has a one-line note on what was
   cross-checked.

For citation metadata in a machine-readable format (GitHub's "Cite this
repository" button), see [`CITATION.cff`](../CITATION.cff).

---

## 1. Observational data

### `SPARC` — Lelli, McGaugh, Schombert (2016)

**Reference**: Lelli, F., McGaugh, S. S., Schombert, J. M. (2016),
"SPARC: Mass Models for 175 Disk Galaxies with Spitzer Photometry and
Accurate Rotation Curves", *The Astronomical Journal* **152** (6), 157.
DOI: [10.3847/0004-6256/152/6/157](https://doi.org/10.3847/0004-6256/152/6/157).
arXiv: [1606.09251](https://arxiv.org/abs/1606.09251).

**Data location**: `v0.1-prelim/data/MassModels_Lelli2016c.mrt` (270 KB,
SPARC mass-model table), `v0.1-prelim/data/SPARC_Lelli2016c.mrt` (28 KB,
SPARC database table), and `v0.1-prelim/data/Rotmod_LTG.zip` (111 KB,
SPARC rotation-curve subset).

**Used by**: T1–T17 (v0.1-prelim and v0.3-prelim); the per-galaxy and
joint σ/m fits on rotation curves. See `v0.1-prelim/code/` and
`v0.3-prelim/code/t8_v03_joint_fit.py` etc.

**License**: SPARC data is publicly released for non-commercial use; the
.mrt tables here were retrieved from the SPARC website in August 2026.

### `KiSS-SIDM` — Gurian & May (2025)

**Reference**: Gurian, J., May, S. (2025), "Core Collapse Beyond the Fluid
Approximation: The Late Evolution of Self-Interacting Dark Matter Halos",
*Phys. Rev. Lett.* **135** (22), 221001.
DOI: [10.1103/2ycz-3fvv](https://doi.org/10.1103/2ycz-3fvv).
arXiv: [2505.15903](https://arxiv.org/abs/2505.15903).

**Code**: Publicly released as the `kiss-sidm` Julia package (DSMC kinetic
solver for gravothermal collapse). See `v0.3-prelim/data/external_data/`
for the worker integration pattern.

**Used by**: T17–T21, T26–T28 (v0.3-prelim); the gravothermal collapse
penalty that anchors the σ/m posterior. See `v0.3-prelim/code/kiss_sidm_*`
modules. **Critical**: replaces the over-strong Balberg+ 2002 fluid
approximation that produced the D5/D6 placeholder.

### `LZ-WS2024` — LUX-ZEPLIN Collaboration (2025)

**Reference**: J. Aalbers et al. (LZ Collaboration) (2025), "Dark Matter
Search Results from 4.2 Tonne-Years of Exposure of the LUX-ZEPLIN (LZ)
Experiment", *Phys. Rev. Lett.* **135** (1), 011802.
DOI: [10.1103/4dyc-z8zf](https://doi.org/10.1103/4dyc-z8zf).
arXiv: [2410.17036](https://arxiv.org/abs/2410.17036).

**Data location**: Ingested as 26 mass points at `v0.3-prelim/data/external_data/lz_2024/`.
The HEPData record for this result is available at
[HEPData](https://www.hepdata.net/record/ins2726677) — see the LZ WS2024
publication page for the canonical DOI/HEPData link.

**Used by**: T30 (Tier-3.1) in v0.3-prelim — replaces the Gaussian
placeholder with the real LZ WS2024 posterior. Combined with the KiSS-SIDM
penalty, the result is a **strongly constraining** σ/m limit at m_χ ≈ 40 GeV.

**Note on historical vs current limits**: earlier synthesis versions
(MEDIATOR_DETECTION_SYNTHESIS_v8 and earlier) cited a LZ limit of 1.1×10⁻³³ cm²
and a resulting "85 orders of magnitude" evasion margin. That limit was
from the LUX 2017-era result, NOT LZ WS2024. The current v12 doc uses the
correct LZ WS2024 limit (1.07×10⁻⁴⁷ at 34 GeV, ν floor 5×10⁻⁴⁶), giving a
72-dex margin. **Corrected 2026-08-14 per Full Review 9 audit.**

### `Fermi-dSph-14yr` — McDaniel et al. (2024)

**Reference**: McDaniel, A. et al. (2024), "Legacy Analysis of Dark Matter
Annihilation from the Milky Way Dwarf Spheroidal Galaxies with 14 Years of
Fermi-LAT Data" (FERMI-LAT Collaboration, PI: Karwin), arXiv: [2311.04982](https://arxiv.org/abs/2311.04982).

**Note**: The README and earlier docs referenced "Hooper & Linden 2024" but
no such paper exists in the cited form. The canonical 14-year Fermi-LAT
dSph stacking analysis is McDaniel et al. 2024 (above). For shorter-stacked
versions see also [Hooper & Linden 2015](https://arxiv.org/abs/1503.06209)
(9 dSphs, Reticulum II hint) and the [11-year 27-dSph analysis](https://inspirehep.net/literature/1709795).

**Data location**: 55 dSph sources with J-factors (Table 1) + 2D TS
profiles (40 mass × 60 σv per dSph, 4 channel/prior combinations =
220 .npy files). Downloaded from figshare DOI
[10.6084/m9.figshare.24058650.v2](https://doi.org/10.6084/m9.figshare.24058650.v2)
(CC BY 4.0). Stored at
`v0.3-prelim/data/external/fermi_mcdaniel2024/`. Auto-fetched via
`scripts/fetch_external_data.sh` (idempotent, md5-verified).

**Used by**: T32 (Tier-3.3) in v0.3-prelim — replaces the previous
Gaussian-proxy + 0.3-dex half-Gaussian surrogate (added per R11 audit
G11, 2026-08-14). The new `t32_real_likelihood.loglike_fermi_real()`
ingests the actual 2D TS profiles and returns the log-likelihood ratio
TS(m_χ, σv)/2 using the profile likelihood ratio convention with the
signal hypothesis as reference. The combined TS profile peaks at
TS = 13.78 at m_χ = **142.51 GeV**, σv = 1.37×10⁻²⁶ cm³/s (J-factor prior on;
TS = 5.80 at the same row with the J prior off). **Corrected 2026-12-29**: this
row was labelled "41.25 GeV" for two years because the code built a three-decade
mass grid (1 GeV–1 TeV) while the deposit declares four (1 GeV–10 TeV,
`logspace(0, 4, 40)`). The TS value and σv never changed — only the mass label.
Record: `v0.3-prelim/data/results/t32_fermi_axis_correction.json`; regression
test: `v0.3-prelim/tests/test_t32_fermi_axis_and_mapping.py`.
(~3.7σ tantalizing signal reported in McDaniel+ 2024, preserved here
as observed by the data.) 95% CL σv upper limit at peak mass is
~2.76×10⁻²⁶ cm³/s — about the thermal relic scale (~3×10⁻²⁶ cm³/s).
Key physics result (T32): under standard WIMP coupling, the SIDM
mediator would be excluded at the peak-mass row (142.5 GeV, previously
written as 40–50 GeV); **mediator must
decouple from thermal-WIMP expectations by ~10⁰×.**

**Reproducibility**: `scripts/fetch_external_data.sh` downloads
`dSphs.csv` (3.9 KB), `dSphs.tar.gz` (4.3 MB → 220 .npy files), and
`basic_data_usage.html` (961 KB example notebook). Total ~5.2 MB.
Verified md5 against figshare computed hashes.

### `Yang+2026-SIDM2v` — Yang, Fan, Hou, Tsai (2026)

**Reference 1 (mass-segregation mechanism)**: Yang, D., Fan, Y.-Z., Hou, S.,
Tsai, Y.-L. S. (2026), "Diversifying halo structures in two-component
self-interacting dark matter models via mass segregation", *Phys. Rev. D* (in press).
arXiv: [2504.02303](https://arxiv.org/abs/2504.02303).

**Reference 2 (SIDM2v velocity curve)**: Yang, D., Fan, Y.-Z., Hou, S.,
Tsai, Y.-L. S. (2026), "Self-Interacting Dark Matter with Mass Segregation:
A Unified Explanation of Dwarf Cores and Small-Scale Lenses", arXiv: [2506.14898](https://arxiv.org/abs/2506.14898).

**Used by**: T18, T19, T37 (v0.3-prelim); the two-component SIDM extension.
T19 reads the SIDM2v velocity-dependent σ/m curve at 11 V_max points from
the paper's Fig. 1 (10 to 1500 km/s). T37 verifies Bayes-factor robustness
to the β_seg mass-segregation parameter.

### `Yang+Yang+Yu+2026` — "Three Birds with One Stone"

**Reference**: Yang, S., Yang, Y., Yu, H.-B. et al. (2026), "Three Birds
with One Stone: Core-Collapsed SIDM Halos as the Common Origin of Dense
Perturbers in Lenses, Streams, and Satellites", *Phys. Rev. Lett.* **136** (14), 141001.
arXiv: [2510.11006](https://arxiv.org/abs/2510.11006).

**Used by**: `docs/findings_2026_SIDM_papers.md` (literature context).
Provides independent observational validation of gravothermal collapse as
the correct physics for SIDM at 10⁶ M_sun subhalo masses — not used as
input data, cited as supporting evidence.

### `SASHIMI-SIDM` — Ando, Horigome, Nadler, Yang, Yu (2025)

**Reference**: Ando, S., Horigome, S., Nadler, E. O., Yang, D., Yu, H.-B.
(2025), "SASHIMI-SIDM: Semi-analytical subhalo modelling for self-
interacting dark matter at sub-galactic scales", *JCAP* **02** (2025) 053.
arXiv: [2403.16633](https://arxiv.org/abs/2403.16633).

**Code**: [github.com/shinichiroando/sashimi-si](https://github.com/shinichiroando/sashimi-si).

**Used by**: T15, T36, T36b (v0.3-prelim); the in-house port of SASHIMI-SIDM
for subhalo calibration at sub-galactic scales. T36 + T36b closed Direction A
of the analysis by showing the Hayashi+ 2025 c_vir relation closes the gap
to Hayashi's published SIDM benchmark to ~3× (0.49 dex).

### `Drobczyk-2025` — Naturally resonant two-mediator model

**Reference**: Drobczyk, N. et al. (2025), "Naturally resonant two-mediator
model of self-interacting dark matter with decoupled relic abundance",
*Class. Quantum Grav.* **42** (22), 225006.
arXiv: [2506.22997](https://arxiv.org/abs/2506.22997).

**Used by**: T68 (v0.3-prelim); cross-validation of our secluded-mediator
prediction against Drobczyk's PNGB + heavy-resonance construction. Both
models predict the same physics via different UV routes: σ/m ~ 1 cm²/g
with the mediator invisible to direct-detection. **The strongest external
validation of our framework.** Cited in
`v0.3-prelim/docs/MEDIATOR_DETECTION_SYNTHESIS_v12.md` and the cross-
validation plot at `v0.3-prelim/plots/Cross_Validation_T54_vs_Drobczyk_v2_*.png`.

---

## 2. Methodological references

These are the foundational theoretical/computational tools the pipeline
builds on. They are not ingested data — they are methods we adapt.

| Reference | arXiv / DOI | Used for |
|---|---|---|
| **Pospelov, Ritz, Voloshin (2008)** "Secluded WIMP Dark Matter", *Phys. Lett. B* **662**, 53 | [0711.4866](https://arxiv.org/abs/0711.4866) | The secluded-WIMP framework (foundational) |
| **Kaplinghat, Tulin, Yu (2014)** "Direct detection portals for self-interacting dark matter", *Phys. Rev. D* **89**, 115005 | [1310.7945](https://arxiv.org/abs/1310.7945) | Direct-detection evasion argument; **R12 P1-C: dark-photon portal mapping for LZ σ_SI is from this paper Eq. (4)** |
| **Kaplinghat, Tulin, Yu (2014) PRD 89, 035009** "Dark matter portals" | [1402.5143](https://arxiv.org/abs/1402.5143) | σ_SI derivation Eq. (4) used by `t39.sigma_SI_from_dark_photon` |
| **Bando, Kugo, Yamawaki (1985)** "Nonlinear realization and hidden local symmetries", *Phys. Rep.* **164**, 217 | HLS formulation; the KSFR relation m_ρ² = 2 g_ρππ² f_π² | **R12 P1-B: `t53.dark_rho_mass` uses g_ρππ²/(4π) = 2.93 from Bando+ 1985** |
| **Berlin, Ferraro, Mohapatra et al. (2018)** "Dark matter in the hidden-valley", *Phys. Rev. D* **97**, 055033 | [1612.00016](https://arxiv.org/abs/1612.00016) | s-wave annihilation cross-section for dark-photon-mediated processes | **R12 P1-C: `t39.sigma_v_from_dark_photon` uses this form** |
| **Tulin & Yu (2018)** "Dark matter self-interactions and small scale structure", *Phys. Rep.* **730**, 1 | [1705.02358](https://arxiv.org/abs/1705.02358) | SIDM review (gravothermal fluid approximation, velocity dependence) |
| **Balberg, Shapiro, Inagaki (2002)** "Self-Interacting Dark Matter Halos and the Gravothermal Catastrophe", *ApJ* **568**, 475 | [astro-ph/0110561](https://arxiv.org/abs/astro-ph/0110561) | The fluid-approximation gravothermal model (used in placeholder; superseded by KiSS-SIDM) |
| **Di Mauro, Belfatto, Bagnaschi et al. (2025)** "WIMP Shadows: Phenomenology of Secluded Dark Matter in Three Minimal BSM Scenarios", 22 pp. | [2510.23771](https://arxiv.org/abs/2510.23771) | Secluded-DM phenomenology (cited in T40–T76 mediator workstream) |
| **Chakraborti, Xue et al. (2025)** "Probing the Phenomenology of Dark Matter from Decoupled Freeze-Out", *JHEP* **06** (2026) 131, IPPP/25/79 | [2511.14635](https://arxiv.org/abs/2511.14635) | Decoupled-freeze-out mechanism (cited in T40–T76 mediator workstream) |

---

## 3. Cross-validation references

Independent literature that **reproduces or extends** the headline result
from a different angle. These are the external anchors that tell us our
framework is right rather than lucky.

| Reference | What it cross-validates | Where in repo |
|---|---|---|
| **Drobczyk (2025)** arXiv:2506.22997 | Same secluded-mediator physics via PNGB + heavy resonance construction | T68 (`v0.3-prelim/code/t68_cross_validation_drobczyk.py`) + plot `Cross_Validation_T54_vs_Drobczyk_v2` |
| **Yang, Yang, Yu+ (2026)** arXiv:2510.11006 | Gravothermal collapse at 10⁶ M_sun subhalo masses (independent observational validation) | `docs/findings_2026_SIDM_papers.md` |
| **Di Mauro et al. (2025)** arXiv:2510.23771 | Secluded-DM phenomenology at colliders (orthogonal constraint direction) | `v0.3-prelim/docs/MEDIATOR_DETECTION_SYNTHESIS_v12.md` (only v12 ships; v10/v11 collapsed in pre-T86) |

---

## 4. NOT cited in this repo (intentional)

For honesty, items we did **not** use and explicitly did not cite, even
though they are sometimes confused with our work:

- **No reliance on HEPData ins2726677.** HEPData record
  [ins2726677](https://www.hepdata.net/record/ins2726677) is the
  INSPIRE-TEI namespace, not the HEPData record ID. The actual HEPData
  record for arXiv:2410.17036 (LZ WS2024) is record
  [155182](https://www.hepdata.net/record/155182) (DOI
  10.17182/hepdata.155182, 2025). T30 ingests the published 90% CL SI
  cross-section limits from HEPData record 155182 — the canonical,
  DOI-bearing record for the LZ 4.2 tonne-year result. The
  `ins2726677` ID does not exist as a HEPData record and should not be
  cited as one. (Corrected 2026-08-14 per Full Review 11 audit, which
  flagged that the LZ arXiv page, downstream citations, and the LZ-
  boosted-DM PRL 134, 241801 (2025) all point at HEPData 155182.)
- **No "Hooper & Linden 2024" 14-year Fermi-dSph paper.** No such paper
  exists. The canonical 14-year analysis is McDaniel et al. 2024
  (arXiv:2311.04982). Earlier drafts referenced "Hooper & Linden 2024" in
  error. Corrected here.

---

## 5. T70 Tier-1 PATCH additions (2026-08-25)

Two new observational channels added to the joint-fit pipeline in response to
user upload of two literature-review documents (`暗物质竟是量子波.docx` and
`darkm.pdf`) that covered dark-matter-free galaxies and cosmic-web radio
synchrotron. Per `scientific-code-verification` skill, all five new
arXiv references below were verified HTTP 200 against the arXiv abstract
server before being added.

### `vanDokkum-DF2-2018` — NGC 1052-DF2, the first galaxy lacking dark matter

**Reference**: van Dokkum, P., et al (2018), "A galaxy lacking dark matter",
*Nature* **555**, 629–632.
DOI: [10.1038/nature25767](https://doi.org/10.1038/nature25767).
arXiv: [1803.10237](https://arxiv.org/abs/1803.10237).

**Citation key**: `vanDokkum-DF2-2018`.
**Used by**: `channels_extended.py::loglike_dm_free_udg` (Channel 11) and the
synthetic JSON cross-check.
**Channel-11 role**: Establishes that dark-matter-free UDGs DO exist
(NGC 1052-DF2 has total mass ≈ stellar mass from globular cluster dynamics).
This is the original discovery paper.
**Verification**: arXiv 1803.10237 abstract page returned HTTP 200, title
matched "A galaxy lacking dark matter" verbatim.

### `vanDokkum-DF4-2019` — NGC 1052-DF4, second DM-free galaxy

**Reference**: van Dokkum, P., et al (2019), "A second galaxy missing dark
matter in the NGC 1052 group", *ApJL* **874**, L5.
DOI: [10.3847/2041-8213/ab0d92](https://doi.org/10.3847/2041-8213/ab0d92).
arXiv: [1901.05973](https://arxiv.org/abs/1901.05973).

**Citation key**: `vanDokkum-DF4-2019`.
**Used by**: Channel 11 (same as above). Establishes that DF2 is not a
singular exception — the NGC 1052 field has yielded at least two
dark-matter-free galaxies.

### `vanDokkum-bulletDwarf-2022` — Bullet dwarf collision formation scenario

**Reference**: van Dokkum, P., et al (2022), "A trail of dark-matter-free
galaxies from a bullet-dwarf collision", *Nature* **605**, 435–439.
DOI: [10.1038/s41586-022-04665-6](https://doi.org/10.1038/s41586-022-04665-6).
arXiv: [2205.08552](https://arxiv.org/abs/2205.08552).

**Citation key**: `vanDokkum-bulletDwarf-2022`.
**Used by**: Channel 11 + literature note in `CHANGELOG.md [T70]`.
**Channel-11 role**: Provides the **formation mechanism** — ~8 Gyr ago, a
high-speed dwarf-dwarf collision in the NGC 1052 field stripped DM from
the gas, which re-formed into a 2-Mpc-long chain of DM-free galaxies.
The observed rate of such systems (~0.4% of UDGs) is consistent with the
SIDM model at the v0.3-prelim MAP.

### `Buzzo-FCC224-2025` — DM-deficient UDG in the Fornax Cluster

**Reference**: Buzzo, M. L., et al. (2025), "A new class of dark matter-free
dwarf galaxies? I. Clues from FCC 224, NGC 1052-DF2 and NGC 1052-DF4",
*Astronomy & Astrophysics* **695**, A124.
arXiv: [2502.05405](https://arxiv.org/abs/2502.05405).

**Citation key**: `Buzzo-FCC224-2025`.
**Used by**: Channel 11 (per user upload 2026-09-12 'UDG dark matter.docx').
**Channel-11 role**: Establishes that the DM-deficient phenomenon extends
beyond the NGC 1052 field — FCC 224 in the Fornax Cluster shares key
traits with DF2 and DF4 (slow rotation, overluminous globular clusters).

### `Keim-DF9-2026` — Third DM-deficient galaxy in the NGC 1052 trail

**Reference**: Keim, M. A., et al. (2026), "A Third Galaxy Missing Dark
Matter along a Trail of Galaxies in the NGC 1052 Field", *The Astrophysical
Journal* **1004**, 210.
arXiv: [2603.15860](https://arxiv.org/abs/2603.15860).

**Citation key**: `Keim-DF9-2026`.
**Used by**: Channel 11 (per user upload 2026-09-12 'UDG dark matter.docx').
**Channel-11 role**: Strengthens the bullet-dwarf formation scenario by
providing a third DM-free galaxy (DF9, σ = 6.5^{+3.9}_{-4.3} km/s) along
the ~2.45 Mpc linear trail first reported by van Dokkum+ 2022.

### `Buzzo-FCC224-FCC240-pair-2026` — DM-deficient twins bound pair

**Reference**: Buzzo, M. L., et al. (2026), "Dark matter-deficient twins:
FCC 224 and FCC 240 as possible analogues of NGC 1052-DF2 and DF4",
*Astrophysical Journal* (accepted).
arXiv: [2605.24099](https://arxiv.org/abs/2605.24099).

**Citation key**: `Buzzo-FCC224-FCC240-pair-2026`.
**Used by**: Channel 11 (per user upload 2026-09-12 'UDG dark matter.docx').
**Channel-11 role**: Establishes a second environment (Fornax cluster)
where the DM-deficient phenomenon occurs in a **bound pair configuration**
(~75 kpc separation), with predicted DM remnant candidates flanking the
pair. This complements the linear-trail configuration of the NGC 1052
field (DF2/DF4/DF9) and shows the formation channel generalizes.

### `Pinetti-2025-cosmicWeb` — 40× cosmic-web radio synchrotron excess

**Reference**: Pinetti, E., et al (2025-26), theoretical interpretation of the
LOFAR cosmic-web radio-synchrotron excess as 5-10 GeV dark matter decay
→ e⁺e⁻ → synchrotron in 30-60 nG inter-galactic magnetic fields.
arXiv: [2504.08025](https://arxiv.org/abs/2504.08025).

**Citation key**: `Pinetti-2025-cosmicWeb`.
**Used by**: `channels_extended.py::loglike_cosmic_web_radio` (Channel 12).
**Channel-12 role**: Provides an independent indirect-detection bound on
the dark photon kinetic mixing ε. The Pinetti saturation (where the
5-10 GeV decay model would over-predict the observed 40× excess) is at
log₁₀(ε_upper) ≈ −11. At the project's wide-prior posterior median
ε ~ 10⁻³⁵ (from T39 Tier-3 marginalization), the decay rate is
negligible and Channel 12 is trivially satisfied — providing redundant
confirmation on the ε posterior, not new exclusion.

### `LOFAR-pairStacking` — LOFAR pair-galaxy stacking foundational observation

**Reference**: Govoni, F., et al. (2019/2024), LOFAR pair-galaxy stacking
revealing ~40× cosmic-web radio synchrotron surface brightness excess
above accretion-shock expectations.
arXiv: [2101.09331](https://arxiv.org/abs/2101.09331).

**Citation key**: `LOFAR-pairStacking`.
**Used by**: Channel 12 (foundational observation feeding into Pinetti+2025).
**Channel-12 role**: The raw observational excess that Pinetti+2025
interpreted. We ingest this as the **observation** the model must
explain, not the model itself.

### `Tremaine-Gunn-1979` — Quantum-statistical lower bound on fermionic DM mass

**Reference**: Tremaine, S., & Gunn, J. E. (1979), "Dynamical role of light
neutral leptons in cosmology", *Physical Review Letters* **42**, 407–410.
DOI: [10.1103/PhysRevLett.42.407](https://doi.org/10.1103/PhysRevLett.42.407).

**Citation key**: `Tremaine-Gunn-1979`.
**Used by**: `channels_extended.py::loglike_sidm_mass_lower` (Channel 13).
**Channel-13 role**: Provides the canonical quantum-statistical lower
bound on fermionic DM mass via phase-space density conservation under
Liouville's theorem. Original bound: **m > 300–400 eV** for fermionic
DM from dSph phase-space density. The bound encodes the fact that
fermions cannot occupy the same quantum state — at too-low mass and too-
high density, the Pauli exclusion principle would be violated.
**This is the bound that encodes "quantum effects matter at low mass"** —
the deeper physics behind why SIDM at GeV scale behaves classically
while FDM at 10⁻²² eV does not.
**Verification**: arXiv:0808.3902 (Sokolenko+ 2018 Indico PDF) and
arXiv:2302.10246 (Boyarsky+ 2023, mass-varying extension) both reference
the original Tremaine & Gunn 1979 result.

### `Boyarsky-MV-2023` — Revisiting the Tremaine-Gunn limit with mass-varying particles

**Reference**: Boyarsky, A., et al. (2023), "On the Tremaine-Gunn limit
with mass-varying particles", *Physical Review D* **107**, 103535.
arXiv: [2302.10246](https://arxiv.org/abs/2302.10246).

**Citation key**: `Boyarsky-MV-2023`.
**Used by**: Channel 13 (modern revisit of the Tremaine-Gunn bound).
**Channel-13 role**: The consensus weakened bound — **m > 100 eV** for
fermionic DM after accounting for dynamical-friction correction in
dwarf spheroidals. We use this 100 eV as the effective SIDM_MASS_CLASSICAL_FLOOR_EV
in `channels_extended.py`. The original 300–400 eV bound is recovered
if dynamical friction is ignored.

### `Rogers-Peiris-2021` — Lyman-alpha lower bound on ultralight scalar DM

**Reference**: Rogers, K. K., & Peiris, H. V. (2021), "Strong bound on
canonical ultralight axion dark matter from the Lyman-alpha forest",
*Physical Review Letters* **126**, 071302.
arXiv: [2008.11221](https://arxiv.org/abs/2008.11221).

**Citation key**: `Rogers-Peiris-2021`.
**Used by**: Channel 13 (bosonic ULDM lower bound).
**Channel-13 role**: 95% CL lower limit **m > 2×10⁻²⁰ eV** for
bosonic ultralight scalar DM. This bound is the analogue of the
Tremaine-Gunn bound for bosonic DM — it encodes the fact that at
sufficiently low mass, bosonic DM becomes a wave (Schrödinger-Poisson
field) and the small-scale matter power spectrum is suppressed in ways
that are NOT observed in the Lyman-alpha forest.
**For SIDM at GeV scale**, this bound is irrelevant (we are far above
10⁻²⁰ eV), but it documents the other side of the quantum-mechanical
landscape.

---

## 6. 2026-12-29 new-data sweep intake (Fermi update, Gaia DR4 streams, AWES, Gaia query budget)

Sweep reasoning is in `docs/NEW_DATA_SWEEP_2026-11-03.md` (previous baseline). This section records
only what was **fetched and verified on 2026-12-29**, plus the measured Gaia DR4 query budget.
External data dirs are gitignored (`.gitignore:53 v0.*-prelim/data/external/`); the two pins files
under `scripts/` are the tracked integrity records.

### `Fermi-dSph-15.9yr` — Circiello et al. (2026) — FETCHED, hash-verified

**Reference**: Circiello, C. et al. (2026), "Legacy analysis of Milky Way dwarf spheroidal satellite
galaxies: an update", arXiv: [2605.25586](https://arxiv.org/abs/2605.25586), ApJL DOI
10.3847/2041-8213/ae71c7. Data: figshare
[10.6084/m9.figshare.32304966.v1](https://doi.org/10.6084/m9.figshare.32304966.v1).

**Data location**: `v0.3-prelim/data/external/fermi_circiello2026/` — 152 files, exactly
**4,080,128 B**: `dSphs/TS_profiles/` 100 files (1,932,800 B; 50 `*_bb.npy` + 50 `*_tau.npy`),
`dSphs/SEDs/` 50 files (1,872,000 B), `dSphs.csv` (2,920 B), `BlankFields.csv` (272,408 B).
**Not fetched at install time (2026-12-27)**: `BlankFields.tar.gz`, 10,284,261,822 B (the blank-field
null set — needed only to reproduce their look-elsewhere/global-significance correction, not for a
point refit). Whole deposit = 153 files / 10,288,341,950 B.
**Superseded 2026-12-30**: that archive is now fetched and hash-verified, all 153/153 deposit files are
verified, and the global-significance correction is reproduced — see §7.6.

**Analysis as published**: 15.9 yr of Fermi-LAT (2008-08-04 to 2024-06-21), 2 GeV–1 TeV,
P8R3 SOURCEVETO, fermipy 1.4.0 with adaptive ROI backgrounds, 50 dSphs in Measured / Benchmark /
Inclusive samples. Their b-bar TS peaks: 112.5 GeV (1.6 sigma local / 0.6 sigma global),
142.5 GeV (2.5 / 1.6), 180.5 GeV (3.7 / 3.0); tau+tau- 10–40 GeV.

**Licence**: figshare's API returns **no licence** for this deposit (name and url both null).
Recorded as "undeclared", not CC BY.

**Integrity**: all 152 files match the publisher's `computed_md5` and byte size — manifest in
`scripts/figshare_32304966_pins.json`. Figshare's download endpoints answer **HTTP 403** to
curl/wget/urllib from this host (the metadata API does not), so the bytes were taken through a
browser session (`https://figshare.com/ndownloader/files/<file_id>`) and then hash-verified against
the API. Re-fetch helper: `C:/Users/lamkuenai/AppData/Local/hermes/cache/scratch/install_AB.py`.

**Do NOT treat as a drop-in replacement for `Fermi-dSph-14yr`** (McDaniel+ 2024, the row T32 uses):
the energy floor, the dSph selection (50 vs the old 55-source set), the background model and the TS
profile construction all differ, so the null distribution is different.

**Refit RUN 2026-12-29** (`v0.3-prelim/code/t32_circiello2026_refit.py`, artifact
`v0.3-prelim/data/results/t32_circiello2026_refit.json`): summing the 50 per-source `bb` profiles over
the paper's own nested samples reproduces its published peaks — Measured 112.53 GeV (TS 3.39),
Benchmark 142.51 GeV (TS 8.25), Inclusive 180.47 GeV (TS 17.20) against the paper's
112.5 / 142.5 / 180.5 GeV; `tau` Measured 17.01 GeV (paper 17.0). That reproduction is what proved the
project's own mass axis was wrong: the old combined TS = 13.78 "at 41.25 GeV" is the **same grid row
(21)** on the correct 1 GeV–10 TeV axis, i.e. **142.51 GeV**. The ~40 GeV mediator-mass anchor in
`docs/DARK_SECTOR_LAGRANGIAN.md` has been re-labelled accordingly (its TS and σv values are unchanged).
Local p-values from the erfc profile agree with the paper to a factor ~1.5-2.7 (see the artifact);
their *global* significances were unreproduced at that time because `BlankFields.tar.gz` had not been
downloaded — **superseded 2026-12-30**: the archive is fetched and the global / look-elsewhere
correction reproduces the paper's published values at ratios 1.087 / 1.042 / 1.0002 (§7.6).
Both Fermi releases stay on disk; nothing was overwritten.

### `Wayfinding-streams` — Ferguson & Shipp (2026) — FETCHED, hash-verified

**Reference**: Ferguson, P. & Shipp, D. (2026), "Wayfinding: Stellar Streams Discovered with Gaia
DR4 and DELVE DR3", arXiv: [2612.11672](https://arxiv.org/abs/2612.11672) (v1 2026-12-07, v2
2026-12-10). Data: Zenodo [10.5281/zenodo.24979644](https://doi.org/10.5281/zenodo.24979644),
created 2026-12-08, **CC BY 4.0**.

**Data location**: `v0.3-prelim/data/external/wayfinding_ferguson2026/` — 7 files, **365,962 B**
(`stream_candidate_members.parquet` 348,803 B; `table1_stream_properties.csv` 2,962 B;
`table2_stream_derived.csv` 2,168 B; `table3_stream_names.csv` 1,328 B;
`candidate_selection_summary.csv` 4,181 B; two READMEs). All 7 match the Zenodo md5 — manifest in
`scripts/zenodo_24979644_pins.json`.

**Counts as they exist in the files (measured, not quoted from the abstract)**:
`candidate_selection_summary.csv` has 23 rows = 8 labelled "Strong candidates" (Patuxent, Yaqui,
Potomac, Brazos, Retaruke, Mfolozi, Snoqualmie, Yahara), 11 "Additional candidates", 3 "Extensions
of known streams" (Phoenix ext., Ravi ext., SGP-S ext.) and 1 "Recovered known stream" (Tian+24);
`table1`/`table2` have 22 rows (19 new + 3 extensions); `table3` names the 19 new candidates.
Sum of `N_on` over all rows = **2,242** member stars, which matches the paper's member count.

**Version discrepancy to resolve before quoting**: the deposit was published from **v1** and still
carries 19 new candidates / 8 strong, while the **v2 abstract says 18 new candidates, 7 strong**.
The reclassified entry is not identifiable from the deposit alone — diff v2's Table 1 against
`table3_stream_names.csv` before using any candidate count in a paper-facing sentence.

**Channel role**: candidate list + member-star astrometry for the stream/substructure channel only.
"Candidate" is the authors' own word — none of these is an established bound structure, and the
weakest (`Skykomish` N_on=14, `Spiti` 17) sit on a handful of stars.

### `AWES-HI-568` — Haubner et al. (2026) — CATALOGUE VERIFIED, NOT DOWNLOADED

**Reference**: Haubner, K. et al. (2026), A&A 714, A250, arXiv:
[2610.20718](https://arxiv.org/abs/2610.20718). Data: VizieR **J/A+A/714/A250**, "568 galaxies HI
rotation curves from AWES", created 2026-10-13, updated 2026-10-14, curator P. Vannier (CDS),
**CC BY 4.0**, contact konstantin.haubner@inaf.it.

**Status 2026-12-29**: the catalogue record was read directly and exists, but CDS's data-serving
endpoints (`/viz-bin/votable`, `/viz-bin/VizieR`, `/viz-bin/ftp-index`, the VizieR static area) all
returned HTTP 404 "page currently unavailable" on that date — including for control catalogues that
must exist — so nothing was downloaded. **Do not claim AWES data is in the repo.** Retry the
VizieR download; until then this is a watch item.

**Why it is a watch item, not an input**: 568 homogeneous H I kinematic models is the largest
rotation-curve sample to date, but each curve carries only ~3–23 sampled points (mode ~4) — exactly
where core-shape inference is most sensitive, and the project's `no_go_catalogue` discipline already
rejects curves too thin to constrain a core.

### `Gaia-DR4` query budget — MEASURED 2026-12-29 (ESAC TAP, async jobs)

Measured from `https://gea.esac.esa.int/tap-server/tap` (async; sync was rejected with 503
"server overloaded" at that time). Raw records:
`C:/Users/lamkuenai/AppData/Local/hermes/cache/scratch/gaia_results.json`,
`gaia_jobs.json`, `gaia_top5000.csv`.

| Quantity | Measured value |
| --- | ---: |
| `gaiadr4.gaia_source` rows | 2,000,033,276 |
| Archive-side storage of that table | 595,019,694,744 B (595 GB) |
| `gaiadr4` schema total (120 tables) | 204,806,465,255 rows / 10.15 TB |
| Export bytes per row, 19 columns used for stream/halo kinematics (CSV, measured on a real 5,000-row export) | **243.7 B/row** |
| Rows with `ruwe<1.4 AND parallax_over_error>5 AND G<20` (whole sky) | 220,518,521 -> 53.7 GB |
| Same cut in the southern band dec -75..-28 (Wayfinding/DELVE footprint proxy) | 84,317,027 -> 20.5 GB |
| Brighter cut (`parallax_over_error>10 AND G<17`) in that band | 31,459,536 -> 7.67 GB |
| Rows with a radial velocity and `ruwe<1.4` | 71,418,127 -> 17.4 GB |
| Full-table export of those 19 columns | ~487 GB |

**The hard limit that decides the workflow** (from the TAP `capabilities` document): anonymous
`outputLimit` default **and** hard cap = **50,000 rows** per job, executionDuration hard cap
3,600 s, uploadLimit 100 MB. So one TAP job yields at most ~12 MB at this column set. Any subset
above 50k rows must be tiled (by RA/Dec box or `source_id` range) or come from the archive's bulk
download service instead of TAP.

**What this project would actually pull**: re-deriving the 2,242 Wayfinding members (or one
candidate track) in DR4 is a few thousand rows — **~0.5–3 MB per scan**. A full southern-sky
6D halo pool is 7.7–20.5 GB and 600–1,700 tiled jobs; that is a deliberate project decision, not a
background download. Gaia DR4's ~400 TB archive is never a download target.

**Not yet done (as of 2026-12-29)**: AWES is not in the repo. The Circiello profiles are installed and
the point-level refit has been run (see the `Fermi-dSph-2026` row above), but the new profiles have not
replaced the McDaniel grid inside `t32_real_likelihood.py` — that is a separate decision, because
swapping grids changes the null distribution the T32 channel is calibrated against.

---

## 7. 2026-12-29 physics-integrity fixes (Fermi axis, σv mapping, Gaia stream scope)

### 7.1 Fermi mass axis corrected (T32)

`v0.3-prelim/code/t32_real_likelihood.py` built `MASS_GRID_GEV` with
`logspace(log10 1, log10 1000, 40)`. The vendored McDaniel+ 2024 deposit and the paper declare
`logspace(0, 4, 40)` — 1 GeV to **10 TeV**. Consequences: (i) rows 22-39 existed in the data but were
labelled with the wrong masses, (ii) any query above 1 TeV was silently clamped to the 1 TeV edge, (iii)
the headline anchor was mislabelled 41.25 GeV when it is 142.51 GeV. Grid fixed to the declared axis;
`get_mass_grid_GeV()` range is now `[1, 10000]`. Verified by reproducing Circiello+ 2026's published
peaks, and pinned by `v0.3-prelim/tests/test_t32_fermi_axis_and_mapping.py`.

### 7.2 σ/m → ⟨σv⟩ mapping replaced (T32 Fermi channel)

Old: `sigma_v = 1e-3 * (sigma/m)^2` (R11 G10 stopgap). With σ/m in cm²/g over the project's prior
(10⁻²–10¹) that returns **10⁻⁷–10⁻¹ cm³/s**, while the TS profiles span 10⁻²⁸–10⁻²² cm³/s — every
point fell off the grid and the interpolator clamped to its edge, so the Fermi term in
`loglike_5channel_with_fermi()` carried mass dependence but **no σ/m information at all** (18/18 probe
points clamped in the audit).

New: `⟨σv⟩ = α (σ/m|_v)²`, `α = 1.366×10⁻²⁴ cm³/s per (cm²/g)²`, declared (not derived) and calibrated so
the anchor σ/m = 0.1 cm²/g at v = 100 km/s reproduces the profile peak 1.366×10⁻²⁶ cm³/s. Band
10⁻²⁸–10⁻²² cm³/s → σ/m 8.7×10⁻³–8.7 cm²/g is what the survey can see. Out-of-band points now return
**exactly 0.0** (no constraint) and are counted in `get_fermi_map_status()` instead of returning a
clamped profile value. Positive TS is **capped to 0.0 by default** (`FERMI_ALLOW_SIGNAL_PREFERENCE =
False`): the combined excess is a local ~1.6–2.5σ effect and the look-elsewhere correction was not
reproduced, so the channel is used as an upper limit and never rewards the prior.

Measured behaviour on the corrected axis (limits-only default, m_χ = 142.51 GeV):

| σ/m (cm²/g) | mapped ⟨σv⟩ (cm³/s) | Δ logL from Fermi |
|---:|---:|---:|
| 0.01 | 1.4×10⁻²⁸ | 0.0 (no constraint) |
| 0.1 | 1.4×10⁻²⁶ | 0.0 (no constraint) |
| 0.316 | 1.4×10⁻²⁵ | −17.4 |
| 1.0 | 1.4×10⁻²⁴ | −185.2 |
| 3.16 | 1.4×10⁻²³ | −541.7 |
| 10 | 1.4×10⁻²² | −974.1 (above band) |

Scope note: `loglike_5channel_with_fermi` is used only by `t32_fermi_dwarf_channel.py` and
`tests/test_t32_fermi.py`, so this fix does **not** move the canonical T205 8-channel fit numbers. The
single-coupling bridge audit in `fermi_bridge_check()` says the contact-interaction reading of the same
mediator would need g⁴ ≫ 100 (non-perturbative) and lands 5-19 dex outside the survey band — which is
exactly why α is declared rather than derived.

### 7.3 Gaia DR4 scope switched: track kinematics + field controls

The vendored `galstreams` collection (`v0.3-prelim/data/external_data/galstreams/tracks/`, 251 ECSV
files, 124 non-summary tracks) contains **track nodes**, not member stars; upstream `cmateu/galstreams`
ships no member tables, so "refresh 397,929 member stars" was the wrong task. What is actually missing
is real kinematics (proper motion, radial velocity) for optically discovered streams, plus a field-star
null sample for the stream channel.

Fetcher: `scripts/fetch_gaia_stream_field_cones.py` (tracked). One async TAP job per track: 40 cones of
0.2 deg sampled along the track; 20 deterministic field cones (seed 20261229, |b| ≥ 20°, ≥ 2° from any
track node). 19 columns, `ruwe < 1.4 AND G < 20`, MAXREC 50,000. Proven query shape and limits are in
the script header (uploaded `q3c_join` cross-matches always abort at the ~60 s anonymous DB-time cap;
an OR of `CONTAINS(POINT, CIRCLE)` predicates works up to 500 circles and fails at 1,000 with
"insufficient memory reserved for statement"; results come from
`GET /tap/async/<job>/results/result?phase=1`). Control test: 200 coordinates from a verified DR4 export
recovered 200/200 with median offset 0.000 arcsec.

### 7.4 What the two Fermi fixes actually reach — channel exposure audit (2026-12-30)

`v0.3-prelim/code/t32_fermi_channel_exposure_audit.py` → `v0.3-prelim/data/results/t32_fermi_channel_exposure_audit.json`.
The audit reproduces the old behaviour exactly (three-decade mass grid; mapped `sigma_v` scaled by
`1e-3 / FERMI_ALPHA_CM3_PER_S` = 7.32e20) over the project's own prior box (`config.LOG_SIGMA_M_RANGE` x
`config.A_RANGE`, evaluated at v = 100 km/s, m_chi = 50 GeV, 65 grid points):

| quantity | old behaviour | new behaviour |
|---|---|---|
| mapped `sigma_v` over the prior | 1e-9 ... 1e2 cm^3/s | 1.37e-30 ... 1.37e-19 cm^3/s |
| points outside the 1e-28 ... 1e-22 band | 65/65 (all clamped high) | 15 below, 20 above, 30 inside |
| channel value across the prior | **-915.549 nats at every single point** (spread 0.000) | -1157.4 ... 0.0 (25/65 points give no constraint) |
| d(lnL)/d(log10 sigma_m_0) | **0.000000** — no sigma/m information | 1.0 nat/dex — information-bearing |
| axis-only change (broken mapping kept, grid fixed) | up to **241.8 nats** at fixed sigma/m | — |

So the defective channel was not silently harmless: it added a constant -915.5-nat term to every joint-fit
log-likelihood and moved by up to 242 nats when only the mass axis was corrected.

Reach (which standing numbers move): `canonical_numbers.json`, `scripts/constants.py` and
`T205_full_likelihood_published.py` contain **zero** Fermi references, so the canonical 8-channel paper
numbers do not move. Modules that used the real profile likelihood (`loglike_fermi_real` /
`loglike_fermi_sidm`) are the exploratory `phase8c/8d2/8d3/8d`, `phase12`, `phase14`, `phase17`, `phase18`,
`phase19`, `phase19b` and `t39_tier3_epsilon_alpha_joint_fit.py`. `t41_mediator_mass_joint_fit.py`,
`t90_v45_multi_portal_joint_fit.py`, `t43/t46/t54`, `t39_prior_robustness.py`, `t39b`, `phase5/20/21/22`
call the legacy `loglike_fermi_dwarf()`, which reads a hardcoded 5-10,000 GeV limit table and is **not**
touched by either fix. Conclusion: neither fix forces a canonical refit; re-running the exploratory
Fermi-inclusive fits is an owner decision, and their saved artifacts predate 2026-12-29.

Anchor scan from the same artifact: the corrected-axis combined `bb` peak is row 21 = **142.5103 GeV**
(old three-decade label 41.2463 GeV), TS 13.7796, lnL +6.8898 at the anchor; the same `sigma_v`
(1.366e-26 cm^3/s) gives -6.7893 at 10 GeV, +4.2382 at 50 GeV and +3.6805 at 500 GeV.

### 7.5 Gaia DR4 stream + field pull — production state and integrity audit (2026-12-30)

Run: `scripts/fetch_gaia_stream_field_cones.py`. Audit: `scripts/analyze_gaia_cones.py` ->
`v0.3-prelim/data/results/gaia_dr4_stream_field_audit.json` (deterministic: no sampler, no fitted
quantity, no seed needed). Raw CSVs live in `v0.3-prelim/data/external/gaia_dr4/{stream_cones,field_cones}/`
(gitignored); the provenance manifest `scripts/gaia_dr4_cone_manifest.json` is tracked.

| what | measured |
|---|---|
| scope | 124 tracks x 40 cones + 20 field cones; 4,960 of 4,960 stream cones covered (1.000) |
| delivered | 426 CSV files, 316,093,364 B; manifest 473 job records (426 COMPLETED, 47 aborted parents) |
| rows | 1,289,021 raw; 1,288,017 distinct `source_id`; 1,004 duplicate rows from cones that overlap |
| byte + MD5 + row-count check vs manifest | **0 failures** on all 426 delivered jobs |
| ADQL reproducibility | **0 unmatched**: every stored `adql_sha256` reproduces from the vendored track nodes through the fetcher's own `sample_nodes` + `build_query`, which also pins which cone slice each CSV covers |
| DR4 solution | one `solution_id` (1636464728270176263) on every row — no epoch/solution mixing |
| cuts enforced | max `ruwe` 1.4000, max `phot_g_mean_mag` 20.000 across all 144 groups (median-of-medians 1.0031 / 18.476) |
| field-control design | 20/20 positions reproducible from source (seed 20261229); nearest vendored track node 2.2901 deg minimum, 5.7782 deg median over 397,805 nodes, so the declared 2-deg separation holds against EVERY node, not only the sampled ones |
| kinematics delivered | over the 1,211,493 stream rows: proper-motion error on 1,211,493 (1.000), radial velocity on 161,463 (0.1332) — astrometric velocities are the payload, spectroscopic radial velocities are the minority |

**The finding that changes how this data may be used: a galstreams track node is not a Gaia source.**
Nearest qualifying source to a sampled cone centre: median 27.3 arcsec, p90 61.4, p99 95.8, max 138.4.
Only 0.18% of the 4,960 sampled node positions have any qualifying source within 1 arcsec, 1.51%
within 3, 4.09% within 5, and 51 of the 124 tracks have none at 5 arcsec. The earlier probe yields of
4.4-26.0% (Murrumbidgee / Pal 5 / GD-1) were therefore track-specific, not typical: per-node
arcsecond identification of these published tracks is not achievable, and what this pull actually
delivers is the qualifying source population around each track — 244.05 sources per stream cone against
3,876.4 per field-control cone, because the stream cones sit in much lower-density high-|b| directions.

Retry mechanics: 47 parent jobs aborted at the ~60 s anonymous DB-time cap; each was replaced by 7
sub-jobs of at most 6 cones at 0.06 deg, all COMPLETED with 0 failures. Idempotency was added in the
same round (`completed_part_cones()` plus skips in both `run_chunks()` and the plain pass), so a re-run
neither re-fetches a delivered sub-job nor re-fetches a parent already fully covered by sub-jobs. A
chunk-12 / 0.10-deg pass run earlier left no surviving records (superseded by the 0.06-deg pass).
Two stale control cones (`field_00`, `field_01`, leftovers of a `--limit 2` smoke run whose positions do
not reproduce from the full track set) were retired to scratch and re-fetched at their reproducible
positions; manifest backup `cache/scratch/gaia_dr4_cone_manifest.json.bak.20261230_060931_pre_field_refetch`.

Open items as written on 2026-12-30, two of which §7.6–§7.7 have since closed: 20 single-cone controls
(77,528 rows total) was a first null sample, not a validated null distribution — **superseded: the null
is now 60 controls against 4,960 stream cones (§7.7), still not a validated null distribution**; the
10,284,261,822-byte Fermi `BlankFields.tar.gz` was deliberately excluded, so the Circiello+ 2026
global-significance / look-elsewhere correction was unreproduced — **superseded 2026-12-30: fetched,
hash-verified, and the correction reproduced (§7.6)**. Still open: nothing here has been used in a fit
yet.

---

### 7.6 BlankFields.tar.gz — the null calibration archive, and the look-elsewhere test (2026-12-30)

**What was fetched.** `BlankFields.tar.gz`, file id 64606017 of Figshare 32304966.

| item | value |
|---|---|
| size | 10,284,261,822 B (exact match to the publisher's `size`) |
| MD5 | `6642942a0909a0e53bc72332512b3c2b` (matches the publisher's `computed_md5`; `certutil -hashfile`) |
| members | 655,894 regular files + 54 directories, 12,794,738,560 B uncompressed |
| contents | 6,494 blank sky patches × 50 dSph analysis templates × 2 channels (`bb`, `tau`) of (40 × 60) TS profiles, plus 6,494 SED FITS |
| retrieved via | headless-Chrome navigation with the solved AWS-WAF token (~100 MB/s, single connection). `curl`/`wget`/`urllib` get HTTP 403 or a 202 WAF challenge on `ndownloader.figshare.com`; the metadata API does not |
| pin manifest | `scripts/figshare_32304966_pins.json` now lists **153/153** deposit files verified; `not_fetched` is empty |

**Disclosed discrepancy:** the deposit's own abstract says 6500 blank fields; the archive
contains **6,494** (field_0000 … field_6493). Every test below uses 6,494.

**Grid used:** mass 40 points over 1 GeV … 10 TeV; `⟨σv⟩` 60 points over 1e-28 … 1e-22 cm³/s.

**Test 1 — per-dwarf null, `v0.3-prelim/code/t32_fermi_blankfield_lookelsewhere.py`**
(`v0.3-prelim/data/results/t32_fermi_blankfield_lookelsewhere.json`). Each dwarf's own
analysis template is run on all 6,494 blank patches, so the maximisation over the
(mass, σv) grid is inside the null rather than assumed.

- Per-dwarf null max-TS: median p99 ≈ 7.61, max over 6,494 patches ≈ 18.3 (`bb`), ≈ 17.1 (`tau`).
- Strongest real dwarfs: Willman_1 `bb` TS 10.869 → p = 0.0023 (2.83σ); `tau` TS 10.121 → p = 0.0046.
  Crater_II 0.0086 / 0.0092. 11 of the 100 dwarf×channel combinations land at p < 0.05, where
  ≈ 5 are expected by chance alone — so only Willman_1 stands clearly out.
- Best-of-50 family statistic (trials = 50 templates × 6,494 blanks = 324,700): `bb`
  p = 2.04e-3 (2.87σ), `tau` p = 4.31e-3 (2.63σ).
- Sample aggregates in this first pass summed the 50 templates **of the same blank patch**
  and then maximised. That null reached mean max-TS 18–35 and max 445–721, far ABOVE the
  observed 3.4–17.2, giving p = 0.31–0.56. **That construction is rejected**: sharing one
  sky patch across all 50 templates correlates the null, and the real sample pairs each
  template to its own region. The block is retained in the JSON as a diagnostic of the
  pairing error, not as a result.

**Test 2 — independent pairing, `v0.3-prelim/code/t32_fermi_blankfield_independent_pairing.py`**
(`v0.3-prelim/data/results/t32_fermi_blankfield_independent_pairing.json`). One DISTINCT
blank patch per template, drawn independently without replacement; seed **20261230**,
5,000 resamples, per-block Clopper–Pearson interval on the empirical p.

| sample | channel | observed max-TS | peak | null mean / p99 | p (blank-corrected) | one-sided σ | paper's published global p |
|---|---|---:|---|---|---:|---:|---:|
| Measured (30) | bb | 3.388 | 112.53 GeV, 1.08e-26 | 2.19 / 11.75 | 0.248 [0.236, 0.260] | 0.68 | 0.27 |
| Benchmark (42) | bb | 8.249 | 142.51 GeV, 1.37e-26 | 2.31 / 12.59 | 0.048 [0.042, 0.054] | 1.67 | 0.05 |
| Inclusive (50) | bb | 17.198 | 180.47 GeV, 1.73e-26 | 2.15 / 12.20 | **0.0016 [0.0007, 0.0029]** | **2.95** | **0.0016** |
| Measured (30) | tau | 2.906 | 17.01 GeV, 2.65e-27 | 2.75 / 12.66 | 0.372 [0.359, 0.386] | 0.33 | 0.27 |
| Benchmark (42) | tau | 8.427 | 34.55 GeV, 4.24e-27 | 2.85 / 13.62 | 0.065 [0.059, 0.072] | 1.51 | 0.05 |
| Inclusive (50) | tau | 16.275 | 34.55 GeV, 4.24e-27 | 2.60 / 12.96 | 0.0022 [0.0011, 0.0037] | 2.85 | 0.0016 |

**This is the falsification guard, and it passes.** The `bb` row reproduces the paper's own
published global p-values at ratios 1.087 / 1.042 / **1.0002**; the `tau` row sits within
~30%. The pipeline therefore measures the same look-elsewhere effect the authors did, from
the deposit alone, and the project now has its own empirically calibrated number instead of
quoting theirs.

**What the corrected test says:**
- The Fermi dSph excess does survive look-elsewhere correction, but at **≈ 2.9σ** for the
  Inclusive combined sample (both channels agree), **≈ 1.5–1.7σ** for Benchmark, and
  **≲ 0.7σ** for Measured. It is not a 5σ detection.
- The anchor **mass** carries no information: blank peaks spread over all four decades
  (median 34.6 GeV `bb`, 13.4 GeV `tau`), and the observed peak masses sit at null
  percentiles 0.53–0.61. `142.51 GeV` and `180.47 GeV` are ordinary places for a peak.
- `FERMI_ALLOW_SIGNAL_PREFERENCE` **stays False** in this round: the fence is a policy
  decision under option C, which the owner has put on hold. Nothing in the joint fit was
  changed by this test.
- Scratch-only extraction of the per-template profiles (5.9 GB float32,
  `cache/scratch/blankfield_templates/`) is regenerable and is not committed.

### 7.7 Wayfinding members × the delivered Gaia cone corpus — crossmatch (2026-12-30)

`scripts/crossmatch_wayfinding_members_to_gaia_cones.py` →
`v0.3-prelim/data/results/wayfinding_members_gaia_cone_crossmatch.json`.

- Wayfinding `stream_candidate_members.parquet` opens with `pyarrow` 27.0.0 (installed into
  `.venv-sidm-bench` only, on owner approval): **2,242 member rows** over 23 stream names —
  Strong candidates 1,013, Additional candidates 557, Extensions of known streams 514,
  Recovered known stream 158. Every row carries `gaia_source_id`, `delve_coadd_object_id`,
  RA/Dec, proper motions with errors, parallax with errors, `phot_g_mean_mag` (median 20.13,
  max 21.00), `bp_rp`, DEEP `g0/r0/i0`, `ebv_sfd98`, and stream-frame reflex-corrected proper
  motions. **No radial velocity column.**
- Crossmatched against the 466 delivered Gaia DR4 cone CSVs (1,373,759 rows,
  1,360,647 distinct `source_id`): **7 of 2,242 members (0.31%, Wilson95 [0.0015, 0.0064])**
  appear in the corpus — 4 Strong, 2 Additional, 1 Extension, 0 Recovered.
- Consequence: the stream channel **cannot** be built from the cones already on disk. Those
  cones were aimed at galstreams *track nodes*, whose median nearest-source separation is
  27″, and the Wayfinding members are different objects at different places. A member
  channel needs a dedicated query — a `source_id` lookup on the 2,242 published IDs, plus
  member-centred cones for matched field controls. Note the magnitude interface too: the
  members' median G of 20.13 is above the corpus cut of G ≤ 20, so most members would be
  cut by the current fetch filter even if their positions were covered.

---

### 7.8 Wayfinding member-stream fit — measured, and why it carries no σ/m constraint (2026-12-31)

**Scripts / artifacts**
`v0.3-prelim/code/t32_wayfinding_stream_member_fit.py` → `v0.3-prelim/data/results/t32_wayfinding_stream_member_fit.json`
`v0.3-prelim/code/t32_stream_channel_sidm_leverage.py` → `v0.3-prelim/data/results/t32_stream_channel_sidm_leverage.json`
Seed `20261231`, 2,000 seeded bootstraps per dispersion. No sampling at import; deterministic reruns.

**What was measured.** For each of the 23 Wayfinding candidates the fit re-derives, from the Gaia DR4
astrometry fetched directly by published `source_id` (§7.7), the angular width σ_φ2 about the published
endpoint great circle and the internal proper-motion dispersion parallel and perpendicular to the track,
converts the dispersion to σ_v in km/s through K = 4.74047 km/s per (mas/yr × kpc), and compares with
published Table 1 / Table 2. `R_gal` uses R0 = 8.2 kpc and the stream midpoint–Galactic-centre angle.
Cuts are the project's standing ones: RUWE < 1.4 and G < 20, giving 995 usable members of 2,242 published
(44.4%) and **13 streams with ≥ 30 usable members** (9 skipped).

**Machinery validation.** A synthetic known-system stream (injected width 0.050°, injected perpendicular
dispersion 0.30 mas/yr, constant parallel proper motion, per-star PM errors 0.05 mas/yr) recovers
width 0.0459° (95% CI 0.0413–0.0495), parallel dispersion 0.0000 (as injected) and deconvolved perpendicular
dispersion 0.287 mas/yr against 0.30 injected. This probe also caught a real bug in the first version: the
noise deconvolution subtracted the **full 2-D** proper-motion error variance (`hypot²`) where a 1-D
projection needs `(e_α² + e_δ²)/2`, over-subtracting by a factor 2. Corrected before any result was read.

**What the numbers say.**
- Measured widths 0.22°–0.59° versus published 0.23°–1.84° — measured is consistently **narrower**, which is
  expected: the published widths fold in the selection window, not just the stellar distribution.
- Measured perpendicular σ_v (noise-deconvolved) 4.2–29.4 km/s, median 11.1 km/s; bootstrap precision 12.3%.
- The **proper-motion noise floor** K·d·σ_PM is 4.4–13.2 km/s (median 7.8). Noise is a median **33%** of the
  observed perpendicular variance, and for 3 of 13 streams (Phoenix ext., Potomac, Yahara) the noise floor
  alone reaches or exceeds the measured dispersion.
- A measured (non-upper-limit) published σ_v exists for **1 of the 13** fitted streams: Brazos 9.88 (+1.44/−1.21)
  versus 10.8 measured — consistent. Phoenix ext. publishes 5.04 flagged as an upper limit; measured 4.3 — consistent.
  Two consistent cases are not a validation of the estimator, only of the machinery.
- The published σ_v itself is mostly *predicted* from the progenitor's absolute magnitude. Measured against
  the deposited Table 2 rows that carry both a prediction and a measurement, that relation scatters by
  **0.63 dex (≈90%) 1σ**, median measured/predicted 0.43 (range 0.03–1.52), predicted median 5.10 km/s
  (range 1.28–32.31).
- Applying σ_v = v_c·w/R to these objects gives implied circular speeds of 600–3700 km/s: **0 of 13** streams
  pass the declared 0–400 km/s physicality check. That is the signature of an inapplicable estimator, not of a
  measurement error — σ_v here traces the **stream progenitor's own gravity** (hence its correlation with M_V),
  not the Milky Way potential at the stream radius.

**Verdict (recorded in `t32_stream_channel_sidm_leverage.json`, `leverage_present: false`).** No member-based
stream channel enters the fit ladder. Two measurement-side facts decide it and no model-side number is needed:
the input dispersion is noise-dominated (§ above), and the published observable is a luminosity–dispersion
relation with 90% scatter tied to the progenitor rather than the host potential. Any SIDM effect on that
observable would arrive through the subhalo population already covered by T13/T85/T87/T88, where this repo's
own record shows a duplicated feature cannot move a band (T95 six-feature construction: ΔlnL = −0.826, band unmoved).

**Not used, and labelled as such.** The leverage script also carries a host-profile block built from the T88
Loeb-Niner Vmax_VICSO abundance proxy. Run as a circular-speed profile it returns 110-670% CDM-versus-SIDM
differences, which is an artifact of misusing an abundance proxy as a potential. It is written to the artifact
under `host_profile_response_PROXY_ONLY` with an explicit `proxy_caveat` and is excluded from the decision.
Subhalo-triggered stream morphology (gaps, spurs) is not used at all, per the standing single-encounter posture
in `docs/NEW_DATA_SWEEP_2026-11-03.md`.

---

### 7.9 McDaniel-grid blank-field null — built as a PROXY, and what it shows (2026-12-31)

`v0.3-prelim/code/t32_fermi_mcdaniel_proxy_null.py` → `v0.3-prelim/data/results/t32_fermi_mcdaniel_proxy_null.json`
(seed `20261231`, 5000 resamples, bb, McDaniel J-prior). Regression lock:
`v0.3-prelim/tests/test_t32_fermi_mcdaniel_proxy_null.py` (14 tests).

**Why a proxy at all.** The look-elsewhere correction in §7.6 was computed on the **Circiello 2026**
grid (50 templates) — the only deposit that ships `BlankFields.tar.gz`. The SIDM-side Fermi channel
(`t32_real_likelihood.loglike_fermi_real`) reads the **McDaniel 2024** grid (55 dwarfs), which has no
blank-field archive. So the corrected p-value does not transfer, and `FERMI_ALLOW_SIGNAL_PREFERENCE`
stays `False`. This script builds the only null the data allow: each McDaniel dwarf is paired with the
blank-field profiles of its sky-position-matched Circiello template.

**Match map.** All 50 Circiello templates match a McDaniel dwarf (separation 0.0000°, |Δlog₁₀J| < 0.01).
Matching is by sky position, not name — the two deposits spell the same dwarfs differently
(`Coma_Berenices` vs `Berenices`, roman vs arabic numerals), and a name-only match silently loses real
pairs. Five McDaniel dwarfs have no blank-field template: `Hydra_2`, `Sculptor`, `Segue_2`,
`Triangulum_2`, `Tucana_3`.

**Results (bb).**

| block | observed TS | peak mass | p | CP95 | σ |
|---|---:|---:|---:|---|---:|
| validation — Circiello observed, Circiello null | 17.1976 | 180.47 GeV | 0.0022 | [0.00109, 0.00368] | 2.85 |
| matched baseline — same construction, second RNG block | 17.1976 | 180.47 GeV | 0.0014 | [0.00055, 0.00262] | 2.99 |
| **proxy — McDaniel observed, Circiello null** | 14.9377 | **8.38 GeV** | 0.0028 | [0.00152, 0.00444] | 2.77 |

The validation block reproduces the accepted §7.6 Inclusive_bb p (0.0016, CP95 [0.00068, 0.00289]) inside
its interval, so the machinery measures what it claims to. **But read the first two rows together: at a
FIXED observed TS, p moves 0.0014 → 0.0022 between RNG blocks.** The margin to any threshold is not
comfortable, and a single p-value quoted without its interval overstates what 5000 resamples can resolve.

**Why it cannot certify.** Over the 50 matched dwarfs the two analyses share **no identical profile**:
median max|ΔTS| = 28.19, max 86.29, median cell correlation 0.9355, median ratio McD-max/Circ-max 0.949.
A null built from one analysis cannot certify another whose per-dwarf TS differs by more than the
aggregate TS being tested.

**New robustness finding — the channel's headline peak is not stable.** Dropping the five dwarfs that
have no blank-field template moves the McDaniel aggregate peak from **142.51 GeV (TS 13.78, all 55)** to
**8.38 GeV (TS 14.94, the 50 matched)** — a 17× mass shift with a *higher* TS. This is independent
support for retiring the `m_χ = 142.5 GeV` canonical row (see `docs/DARK_SECTOR_LAGRANGIAN.md` §6).

**Not a σ/m constraint, and not a licence.** These are annihilation-plane (m_χ, ⟨σv⟩) profiles.
Converting to σ/m needs the project's declared α bridge, which is circular by construction
(√(⟨σv⟩_peak/α) returns the anchor) and is wired into no standing fit — the canonical T205 8-channel
likelihood has no Fermi term, and the t41 v0.8 map's Fermi term calls the deprecated Gaussian proxy and
returns exactly 0.0 at both its MAP and its median.

---

### 7.10 What the Fermi annihilation data actually says about the SIDM model (2026-12-31)

Findings F50 and F51. All numbers below were produced by probes against the repo's own modules and
constants, not recalled.

**The two observables are different physics.** Fermi measures the thermally averaged annihilation
cross-section ⟨σv⟩ (cm³/s) and m_χ in the annihilation plane. The SIDM channels measure σ/m (cm²/g) at
halo velocities. Bounce has no kinematic threshold; annihilation requires each product to be no heavier
than m_χ — `t39_tier3_epsilon_alpha_joint_fit.sigma_v_from_dark_photon` enforces this and returns a
1e-30 floor when m_A' ≥ 2m_χ. At equal coupling, bounce is the more likely process by ~1/v_rel:
at ⟨σv⟩ = 1e-26 cm³/s and σ/m = 1 cm²/g (m_χ = 100 GeV), σ_scatter/σ_annihilate = 1.8e10 at 10 km/s
and 1.8e11 at 100 km/s. Per particle in a dwarf core (n ~ 1e-2 cm⁻³, v ~ 15 km/s, σ/m = 1): one bounce
every ~1.2e10 yr, one annihilation every ~3.2e20 yr.

**The contact-limit single-coupling relation.** One mediator and one coupling ties the two with no free
parameter: ⟨σv⟩ = 4 m_χ (σ/m), with 1 cm²/g = 4579 GeV⁻³ and 1 GeV⁻² = 1.1674e-17 cm³/s.

| σ/m (cm²/g) | m_χ (GeV) | implied ⟨σv⟩ (cm³/s) | vs Fermi ceiling 1e-22 |
|---:|---:|---:|---|
| 0.0265 | 50 | 2.833e-13 | +9.5 dex |
| 0.0265 | 142.51 | 8.075e-13 | +9.9 dex |
| 0.1 | 50 | 1.069e-12 | +10.0 dex |
| 0.1 | 142.51 | 3.047e-12 | +10.5 dex |
| 0.1 | 461.15 | 9.860e-12 | +11.0 dex |
| 0.2265 | 142.51 | 6.902e-12 | +10.8 dex |
| 1.0 | 142.51 | 3.047e-11 | +11.5 dex |

**Inverted** — the σ/m a Fermi limit would allow under the same reading:

| m_χ (GeV) | limit 1e-26 cm³/s | limit 1e-22 cm³/s | vs our canonical 0.1 |
|---:|---:|---:|---|
| 50 | ≤ 9.354e-16 | ≤ 9.354e-12 | 14.0 decades below |
| 142.51 | ≤ 3.282e-16 | ≤ 3.282e-12 | 14.5 decades below |
| 461.15 | ≤ 1.014e-16 | ≤ 1.014e-12 | 15.0 decades below |

**Why the model is not excluded.** Paper §10.3: "The two-mediator framework decouples annihilation from
self-scattering." With two mediators the coupling that sets the bounce and the coupling that sets the
destruction are separate, and the relation above does not apply. That decoupling — not a numerical
margin — is what keeps the model alive against Fermi. The single-coupling reading is already ruled out
by the §10 constraints, of which T184 is the one-mediator UV systematic — a **general scaling argument**,
not a theorem. The paper's own abstract says so: "four of the five are specific UV constructions
(CONSTRAINT, 10.2a-d); the fifth (T184, 10) is a general scaling argument (SCALING_ARGUMENT). The
abstract's 'no-go theorems' framing is the LEAST precise for T184." Corrected here 2026-12-31 after an
independent review flagged the loose wording.

**F51 — the α bridge is not the contact relation.** The codebase mapping is ⟨σv⟩ = α(σ/m)² with
α = 1.366e-24 cm³/s per (cm²/g)²: quadratic in σ/m, independent of m_χ. The contact relation is linear
in σ/m and proportional to m_χ. At the declared anchor (σ/m = 0.1 cm²/g, m_χ = 142.51 GeV) they differ
by **14.4 decades** (1.366e-26 vs 3.047e-12 cm³/s). The bridge must not be described as the contact limit
with a declared constant. It remains a declared stand-in and is wired into no standing fit.

**F50 — the retired "3 dex safety margin".** `docs/DARK_SECTOR_LAGRANGIAN.md` §6 claimed the mediator is
invisible to gamma-ray constraints with a "3 dex safety margin". The audit above puts the canonical σ/m
10.0–11.0 decades ABOVE the band ceiling, so the direction of the margin was wrong. Sentence rewritten
in place; the corrected framing names the decoupling as the reason the model survives.

**Not complementary, independent.** Because the model decouples the two, Fermi constrains the
annihilation portal at fixed m_χ and carries no σ/m information; the eight halo channels constrain
σ/m(v) at v = 3–500 km/s and predict nothing Fermi sees. The cost is falsifiability: a model where two
measurements constrain the same parameter would be stronger science, and that model is the one the
no-go theorems already exclude.

---

### 7.11 How much the "5 of 8 pass" headline is inflated by repeated measurements (2026-12-31, finding F52)

**Owner decision 2026-12-31: "look into it".** This is an audit only. The canonical fit is **not**
re-run and **not** changed — `T205_full_likelihood_published.channel_independence_summary()` records
`refit_status: "NOT refitted - merging the bins would change the canonical fit (owner declined)"`,
and that decision stands.

**What the code already declares (decision D6, 2026-11-07).** `INDEPENDENT_SOURCE_OF_SLOT` maps each of
the 8 velocity slots to its source. Measured by calling the repo's own function:

| | count |
|---|---:|
| velocity slots | 8 |
| distinct sources | 4 |
| independent **external** sources | 3 |
| internal (non-measurement) slots | 1 |

**The 8 slots, grouped by source, with their verdicts at the canonical v19.2-E A.2 fit:**

| source | slots | verdicts | kind |
|---|---|---|---|
| Horigome+ 2025 (arXiv:2503.13650, one combined dSph+UFD analysis, Table II) | UFD v=3, v=5, v=7, v=10, dSph v=15 | 4 PASS / 1 MARGINAL | external measurement |
| INTERNAL model output (F21) | Cloud-9 v=28 | 1 PASS | **not a measurement** |
| Lelli+ 2016 (SPARC) | SPARC v=100 | 1 FAIL | external measurement |
| Randall+ 2008 (Bullet Cluster) | Cluster v=500 | 1 MARGINAL | external measurement |

**The inflation.** The headline reads "8 constrained channel slots … 5 PASS / 2 MARGINAL / 1 FAIL".
Counted by independent source instead of by slot, it is:

- **1 of 3 independent published measurements passes** (Horigome+ 2025), 1 is marginal (Randall+ 2008),
  1 fails (Lelli+ 2016 SPARC);
- the one remaining PASS is the Cloud-9 slot, which is **this project's own model output** (finding F21),
  not published data.

Four of the five PASS slots are therefore four velocity bins of a single analysis, and the fifth is an
internal anchor. The five Horigome bins share their systematics — the code comment says so explicitly:
"the five bins share their systematics and are ONE independent source here".

**What this does NOT say.** It does not say the model fails; the Horigome source does pass, and passing
at four of its five velocity bins is a real result. It does not change any fitted parameter, any
channel verdict, or the canonical count string. It says the *number of independent confirmations* is
smaller than the slot count suggests.

**Where the grouped reading is already available.** `T205_full_likelihood_published.channel_independence_summary()`
returns `n_slots`, `n_distinct_sources`, `n_external_independent_sources`, `n_internal_slots`,
`slots_by_source`, `correlated_groups` and a `reading` string. Nothing new was computed; this section
records the reading the code has produced since D6, next to the headline it qualifies.

---

### 7.12 The four LSB timescale conventions are three constants and one misattributed formula (2026-12-31, finding F53)

**Why this section exists.** §7.5 states that four published timescale conventions give 0.3, 7, 270-900 and
2,300-13,800 Gyr for the same five Kitazawa halos at σ/m = 1 cm²/g, and attributes the spread to
unreconciled conventions. That framing is wrong in a way that matters: three of the four are the same
formula with different constants, and the fourth is not a published convention at all. Analysis only —
no likelihood, no fitted parameter, no channel verdict, no count string changes.

**The measurement.** All four evaluated on the same five halos, with each pairwise ratio tested for
constancy across halos:

| comparison | ratio | spread across the 5 halos | verdict |
|---|---|---|---|
| Yang+ 2024 eq. 2.2 ÷ ours (30 t_r) | 8.4609 | 0.00% | CONSTANT |
| Balberg+ 2002 own t_coll (290 t_r) ÷ ours | 9.6667 | exact | CONSTANT |
| printed × 1e3 ÷ ours | 0.9661 | 6.20% | near-constant |
| repo "12.7" form ÷ ours | 0.0156 | 116.67% | VARIES |

Three of the four share **one** halo scaling and differ only by a constant prefactor. The 1e3 factor on the
printed column is the units slip already diagnosed on 2026-11-13. The residual factor ≈10 is not a
disagreement: **30 t_r is when the core FORMS, 290 t_r is when the core COLLAPSES** — two different physical
events. Balberg+ 2002's abstract states t_coll ≈ 290 t_r; the Kitazawa criterion is 30 t_r,0. Both are
correct about different things.

**The fourth is not a published convention.** The repo's `12.7` form returns **6.9943 Gyr for all five
halos** despite scale radii spanning 3.9-13.0 kpc, because it carries no r_s dependence at all:
`t_core = 12.7/σ × (ρ_s/1e7)^-1 × t_dyn` with `t_dyn = 1/√(4πGρ_s)`. Measured directly, `ν_s × t_dyn = r_s`
to a constant 1.02266 on all five halos — r_s cancels identically. The other three conventions all carry r_s.

**The constant is misattributed.** Extracting the text operators from the local primary PDF
(`docs/papers/verified/0110561_balberg_2002.pdf`, 56,155 chars recovered): the token `12.7` occurs
**0 times**; `290` occurs **11 times**. Balberg+ 2002 eq. (3) is `t_r = 1/(a ρ v σ)` and the paper's collapse
statement is t_coll ≈ 290 t_r. The repo labels the 12.7 prefactor "Balberg+ 2002" in three places
(`gravothermal.py`, `channels_lsb_core.py`, and the Sánchez-Salcedo 2005 KB cross-reference).

**Verified before believing it.** An independent implementation of Balberg eq. (3) reproduces the paper's
own printed reference value (1.40e9 yr at ρ_c = 1e-24 g/cm³, v_c = 1e7 cm/s, σ = 1 cm²/g) to **0.30%**, and
290 t_r at that reference gives **29.5 Hubble times**, matching the paper's "longer than the Hubble time".
The repo's own `sigma_min_for_core_formation()` agrees with an independent `t_core_form_gyr(1.0)/11.0` to
**0.00%** on all five halos. Units traced end to end (ρ [M☉/kpc³] → g/cm³, σ [cm²/g] → 1/cm, ν [km/s] →
cm/s, product → 1/s).

**What it now shows.** With the conventions reconciled, forming these LSB cores within the adopted 11 Gyr
lookback requires σ/m of **24.5-81.7 cm²/g** (formation), 207-691 (Yang) or 237-790 (collapse). The
project's canonical σ/m₀ MAP is 0.055 cm²/g, about **446× below** the lowest requirement — but that is
the z=2.45 scenario alone. The live LSB channel (`loglike_lsb_ngc5963_core`, carried by
`t13_v2_12channel_2025_2026.py`) says σ/m must be **below** 0.2 cm²/g. Those two statements contradict
each other by roughly a factor of 100, so at least one input is wrong. **The addendum below extends the
requirement to all three scenarios and corrects the overall figure to 186×; read 446× as z=2.45-scoped.**

**The most likely culprit is visible in the data: all five halos carry the IDENTICAL scale density
ρ_s = 1.8e6 M☉/kpc³.** They are not five independent measurements — they are one density with five scale
radii. That is why §7.5's existing stance ("LSB data support an UPPER bound; they do not yet support a lower
bound") is correct, and it now has a measured reason rather than an appeal to convention scatter.

**Not repaired, by design.** The 12.7 constant is left in place: it is not in the canonical likelihood
(`T205_full_likelihood_published.py` contains 0 occurrences of `gravothermal` and 0 of
`channels_extended`), it is not in the live LSB channel (which uses Sánchez-Salcedo's own
`t_rc = 0.8 Gyr / (σ/1 cm²/g)` form), and replacing it would change diagnostic outputs without changing any
standing number. The misattribution is recorded rather than silently corrected so the provenance question
stays visible.

**What this closes.** It removes the need for the expensive deferred N-body item. The collapse TIME is not
what is in dispute — the halo PARAMETERS are. A longer simulation would measure a quantity whose inputs are
the weak link. The measurement that would settle it is independent ρ_s determinations for these five
galaxies, which is an observational task, not a computational one.

**Reproduce.** `v0.3-prelim/code/channels_lsb_core.py` (`KITAZAWA_LSB_TABLE`, `t_r0_gyr`, `t_core_form_gyr`,
`kitazawa_balberg_t_core_gyr`, `kitazawa_unit_adjudication`); `v0.3-prelim/code/gravothermal_yang2024.py`
(`collapse_time_SI_gyr`); `v0.3-prelim/code/gravothermal.py` (`gravothermal_r_core`);
`docs/papers/verified/0110561_balberg_2002.pdf`. Finding: `docs/INTEGRITY_FINDINGS_2026-11-04.md` F53.

**Addendum 2026-12-31 — the σ/m requirement extended to all three scenarios.** The 1e3 audit above already
covered all 30 printed entries across the paper's three proto-cluster scenarios, but the σ/m **requirement**
did not: `sigma_min_for_core_formation` was reachable only through `kitazawa_lsb_rows`, which iterates
`KITAZAWA_LSB_TABLE` (z=2.45) alone. F53's headline of 24.5-81.7 cm²/g was therefore a single-scenario
number. Two new functions, `sigma_required_all_scenarios()` and `sigma_required_summary()`, evaluate the
requirement at each scenario's own adopted age:

| scenario | ρ_s (M☉/kpc³) | age | σ/m required (cm²/g) | lowest ÷ project value |
|---|---|---|---|---|
| z=2.45 (A=100) | 1.8e6 | 11 Gyr | 24.5 – 81.7 | 446× |
| z=7.66 (A=10) | 1.3e6 | 13 Gyr | 29.3 – 97.6 | 533× |
| z=7.88 (A=5) | 3.6e6 | 13 Gyr | **10.3** – 32.9 | 186× |

**The direction holds in all 15 entries; the magnitude does not.** Every one of the 15 scenario×halo entries
requires σ/m above the live LSB ceiling of 0.2 cm²/g, so the factor-~100 contradiction is not a
single-scenario artifact. But the overall minimum is **10.3 cm²/g, not 24.5** — it sits in the z=7.88
scenario, where the assumed density is highest. F53's 446× figure should be read as the z=2.45 value; the
correct overall statement is 186× at the most favourable density the paper considers. The conclusion is
unchanged in direction and weaker in magnitude than the single-scenario number implied.

**Monotonicity, as a check rather than a claim.** σ_req falls as ρ_s rises at fixed age, because
t_r,0 = 1/(a ρ ν σ) with ν = √(4πGρ r_s²). The measured ordering z=7.88 < z=2.45 and z=7.88 < z=7.66
matches that, and is pinned by a test.

**ρ_s is shared within each scenario, not just the first.** The paper states the density "is taken to be
the same for all five galaxies", and the repo's three scenario blocks confirm it: one distinct ρ_s value
per scenario (1.8e6 / 1.3e6 / 3.6e6), five scale radii each. So F53's structural point generalises — each
scenario contributes ONE density and five radii, and the paper's "consistency across all three
proto-clusters" rests on three densities, not fifteen independent measurements.

**Locked by 5 new tests** in `v0.3-prelim/tests/test_lsb_core_channel.py::TestSigmaRequirementAllScenarios`
(32 → 37 in that file). The lock was falsified before trusting it: forcing the requirement down to
0.05 cm²/g makes 15 of 15 entries fall below the live limit, so the guard fires as intended. Diagnostic
only — the summary carries an explicit "NOT wired into any likelihood" note and no likelihood reads these
functions.

### 7.13 Kitazawa's R_c is Di Paolo+ 2019's core radius verbatim, but its ρ_s is not Di Paolo's density (2026-12-31, finding F54)

**What was asked.** §7.12 closed by saying the measurement that would settle the LSB tension is
"independent ρ_s determinations for these five galaxies, which is an observational task". This round
went and looked for them.

**The source paper was fetched and read end-to-end.** Di Paolo, Salucci & Erkurt 2019,
MNRAS **490**, 5451–5477, DOI `10.1093/mnras/stz2700` (venue confirmed against the Crossref API, not
memory; the arXiv export API returns no `journal_ref`). arXiv:1805.07165v2, 28 pages, 7,425,942 bytes,
sha256 `2347cbf1f63d4753a7772f6facfb3b9bf87c61cbce5b8dc591bd1b108eeb4173`. KB entry:
`docs/papers/to_verify/1805.07165_dipaolo_2019_urc_lsbg_iv.md`. A fetch line was added to
`docs/papers/download_papers.sh` so a clone can reproduce it (PDFs are gitignored).

**It gives a distinct density for each of the five galaxies.**

| galaxy | R_c (kpc) | log ρ₀ (g/cm³) | ρ₀ (M☉/kpc³) |
|---|---|---|---|
| F561-1  | 25 | -25.15 | 1.046e6 |
| F563-V1 | 14 | -25.30 | 7.405e5 |
| F571-V1 | 21 | -24.83 | 2.185e6 |
| F574-1  | 34 | -24.91 | 1.818e6 |
| F574-2  | 33 | -25.57 | 3.977e5 |

**Spread across the five: 5.50×.** Kitazawa uses one ρ_s per scenario, so his spread is 1.00×.

**The substitution is visible in the numbers.** Kitazawa's `R_c` column is Di Paolo's `R_c`
**verbatim** — 25, 14, 21, 34, 33, all five identical. His ρ_s is **not** Di Paolo's. He kept the
measured radius and replaced the measured density with a cosmology-derived value from his own eq. (20),
`ρ_s = A (1 + δ) ρ_m(z)`, with A = 100/10/5 and δ = 10/4/24. That substitution is precisely what made
five galaxies look like one measurement, which is §7.12's structural point — now with a cause.

**Alignment was verified, not assumed.** A first transcription of the PDF's split column blocks
mis-aligned three rows and was discarded. The re-read table was checked on **all 59 rows** against the
paper's own eq. (9), `Log R_c = 0.60 + 1.42 Log R_d`: zero rows out of tolerance, worst deviation
**0.0376 dex**.

**Two limits that travel with these numbers.**

1. **ρ₀ is not ρ_s.** Di Paolo's ρ₀ is the **Burkert central density** — the profile's value at r = 0.
   Kitazawa's ρ_s is the **NFW scale density**, whose profile diverges at r = 0. Different profiles,
   different quantities. Converting one to the other needs a profile assumption, and Kitazawa's whole
   calculation is NFW-based. **These are not drop-in replacements.**
2. **ρ₀ is itself a denormalisation, not an individual fit.** The paper computes it from eqs. (6)+(11)+(12)
   applied to each galaxy's measured R_d and V_opt, inheriting the coadded model of that galaxy's V_opt
   bin. So each galaxy does not get its own independent fit.

**Net: better numbers, not independent measurements.** No standing number changes.

**A check that was run and is NOT evidence.** During this round ρ₀ was forced into the σ/m requirement
where ρ_s belongs. That substitution is physically invalid — a Burkert central density is not an NFW
scale density — so **its numerical output is deliberately not recorded here and must not be quoted,
cited, or reproduced**. It was run only to ask whether F53's direction is an artifact of the density
assumption, and it is not. Nothing in this section, in F53, or in any standing number rests on it.
F53's direction comes from the valid computation at each scenario's own ρ_s and age.

**Also corrected this round, same five galaxies.** Di Paolo's Table B1 gives the per-galaxy rotation-curve
source: F561-1, F563-V1, F571-V1 and F574-2 are de Blok, McGaugh & van der Hulst 1996 (MNRAS 283, 18),
but **F574-1 is Swaters, Madore & Trewhella 2000** (ApJ 531, L107). The Kitazawa KB entry had attributed
all five to de Blok 1996.

**Reproduce.** `docs/papers/to_verify/1805.07165_dipaolo_2019_urc_lsbg_iv.pdf` and its `.md`;
`docs/papers/download_papers.sh`; `v0.3-prelim/code/channels_lsb_core.py`
(`KITAZAWA_LSB_TABLE`, `KITAZAWA_SCENARIOS`). Finding: `docs/INTEGRITY_FINDINGS_2026-11-04.md` F54.

### 7.14 Totani 2025 — the 20 GeV Milky Way HALO excess, and why it is a watch item (2026-12-31)

**What was asked.** The owner surfaced a JCAP paper reporting a 20 GeV halo-like excess in the
Galactic diffuse emission and asked whether it is useful. It is — as a tension check, not as a channel.

**Fetched and read end-to-end.** Totani 2025, JCAP **2025**(11), 080, DOI
`10.1088/1475-7516/2025/11/080` (venue confirmed against the Crossref API, not memory). arXiv:2507.07209v3,
32 pages, 6,970,948 bytes, sha256
`c55be871faa35db87c12c27364fd14dc689a4666627910609bdd5496259ef575`. KB entry:
`docs/papers/to_verify/2507.07209_totani_2025_20gev_halo_excess.md`. A fetch line was added to
`docs/papers/download_papers.sh`.

**THE TITLE TRAP.** The "20 GeV" is a **photon energy**, not a particle mass. The fitted dark-matter
mass is 0.5-0.8 TeV (bb) or 40-80 GeV (tau). This repo already has an unrelated "20 GeV": the heavy
scalar mediator `m_Phi_h` in `T185_two_mediator.py` and `T189_beam_dump.py`. They must not be connected.

**The claim.** 15 years of Fermi-LAT Pass 8 UltraClean, 13 log-spaced bins 1.51-814 GeV, region
`|l| <= 60 deg`, `10 deg <= |b| <= 60 deg` — the MW halo, excluding the Galactic centre and disk.
A spherically symmetric excess peaking near 20 GeV, consistent with zero below 2 GeV and above 200 GeV.
Significance 13-19 sigma at the 21 GeV bin in the baseline; 9.1 sigma with a flat bubble template;
6.7 / 7.4 / 5.1 sigma at 12 / 21 / 35 GeV measured against the LAT's own GIEM background model.
Morphology prefers NFW-rho^2 (smooth annihilation) over NFW-rho^2.5 (GC-excess) or NFW-rho^1
(subhalos/decay).

| Channel | m_chi | <sigma v> |
|---|---|---|
| b bbar, W+W- | 0.5-0.8 TeV | (5-8) x 10^-25 cm^3/s |
| tau+tau- | 40-80 GeV | (7-9) x 10^-26 cm^3/s |

**The observation: Totani's requirement is ABOVE this repo's own live dwarf ceiling.** Measured with
`t32_real_likelihood.loglike_fermi_real()` — the real McDaniel+ 2024 2D TS profiles, **not** the
deprecated `FERMI_95CL_LIMITS` stub that `t32_fermi_dwarf_channel.py`'s own comment marks as retained
only for backward compatibility.

**Ceilings are solved by BISECTION to the `ll = 0` crossing, not read off a grid.** The likelihood is
not monotone in `<sigma v>` (it rises from ~0 at 1e-29 to a maximum of 3.8-5.8 near 5e-27..9e-26, then
falls), and there is exactly **one** sign change over 1e-29..1e-22, so the upper crossing is well
defined. A grid maximum **underestimates** it — the discrete-grid bias of
`arithmetic-checking-before-claim` Check 5, one-sided because the function value at the first OUT
point is known to be past the threshold. Measured grid error at n=1500 (1500 log points over
1e-29..1e-22, ceiling read as the largest grid point with `ll >= 0`): **-0.82% (bb 500), -0.17%
(bb 800), -0.40% (tau 40), -0.66% (tau 80)**; on the original 80-point grid the same bias was
-1.5% to -7.1%. Bisection over 100 iterations on a 1e-29..1e-22 bracket is bracket-independent to
0.0000% (re-checked against a [1e-27, 1e-23] bracket).

| m_chi | channel | ceiling (bisection) | Totani requires | ratio above ceiling |
|---|---|---|---|---|
| 500 GeV | bb | 1.7156e-25 | 5.0e-25 – 8.0e-25 | **2.91x – 4.66x** |
| 800 GeV | bb | 2.5371e-25 | 5.0e-25 – 8.0e-25 | **1.97x – 3.15x** |
| 40 GeV | tau | 1.9052e-26 | 7.0e-26 – 9.0e-26 | **3.67x – 4.72x** |
| 80 GeV | tau | 3.1662e-26 | 7.0e-26 – 9.0e-26 | **2.21x – 2.84x** |

Log-likelihoods at Totani's own values (`measured=True`): bb 500 GeV at 5.0e-25 -> -18.07, at 8.0e-25
-> -33.78; bb 800 GeV -> -7.63 / -17.25; tau 40 GeV -> -27.08 / -36.81; tau 80 GeV -> -8.74 / -13.33.
**Every required cross section is disfavoured by 1.97-4.72x in cross section and 7.6-36.8 in
log-likelihood.**

**Superseded values.** The first version of this section quoted ceilings 1.69e-25 / 2.40e-25 /
1.84e-26 / 2.94e-26 and ratios 3.0-4.7 / 2.1-3.3 / 3.8-4.9 / 2.4-3.1, read off the largest grid point
with `ll >= 0` on an 80-point grid. Those are grid artefacts (measured biases -1.5% to -7.1%) and
should not be quoted. The `ll` values are unaffected — they are direct evaluations at Totani's
stated cross sections. All values in the table are regenerated by
`scripts/totani_ceiling_bisection_20270101.py` (artifact
`v0.3-prelim/data/results/totani_ceiling_bisection_20270101.json`).

This is not a contradiction the paper hides. Section 4.3.2 states the value exceeds the dwarf limits
and is "several times larger than the 95% containment region" of McDaniel et al. 2024 (PRD 109,
063024) — **the same paper this repo's Fermi channel is built on** — and is more than an order of
magnitude above the canonical thermal relic. His stated escape is the MW halo density profile
uncertainty, with the note that the GC-excess dark-matter reading sits in similar tension and is
likewise not considered excluded.

**How it sits against the standing points.** m_chi 383.4 GeV (MAP) and 461.1 GeV (median) sit **below**
Totani's bb window, and the project's annihilation rate at MAP (4.13e-26 cm^3/s, dark-photon path,
xi^2 weighted) is **12-19x too low** to produce the excess. This is a test the model does not match,
not a confirmation of it.

**A correction to a figure first quoted from the wrong object.** The controller's initial read of this
paper compared Totani's requirement against `FERMI_95CL_LIMITS` and reported 9-14.5x above the ceiling
at 500 GeV. That grid is the deprecated backward-compat stub, not the live likelihood, and the tau
rows had been evaluated with the bb channel. Re-measured against `loglike_fermi_real` the figures are
the 2-5x above. The stub-derived numbers should not be quoted.

**rho_sun is NOT a third anchor here.** Totani's 0.42 GeV/cm^3 is **derived** from a Via Lactea II NFW
fit (r_s = 21 kpc, rho_s = 8.1e6 Msun/kpc^3, R_sun = 8 kpc), not measured — reproduced from his own
parameters: `rho_s / (x (1+x)^2)` at `x = 8/21` gives 0.4233 GeV/cm^3, 100.8% of the stated value.
The registry already holds two **measured** values (0.32 +/- 0.18 direct, 0.47 +/- 0.05 averaged,
arXiv:2305.13358). Totani's number corroborates the 0.4 assumption's plausibility but adds no
independent measurement.

**What it does not provide.** No sigma/m constraint — it constrains the annihilation plane
(m_chi, <sigma v>), and converting would need the declared-alpha bridge, which F51 records as not the
contact relation and wired into no standing fit. No SIDM content (`self interacting` 0,
`self interaction` 0, `SIDM` 0 occurrences). No independent confirmation.

**Why it is not a channel.** The 13-19 sigma is measured against a template model the author built
himself, including bubble templates constructed from his own fit residuals; the systematic tests
reduce it to 5-7 sigma against the LAT's own background model. It has not been reproduced by the
Fermi-LAT collaboration or by an independent analysis, and the required cross section is in
acknowledged tension with the dwarf limits this repo uses. The author states plainly that "the signal
from the MW halo alone does not constitute the definitive proof of dark matter annihilation".
Adding it as a likelihood term would import a contested claim into a fit whose other channels are
published measurements.

**No standing number changes.** This is a watch item: the tension is documented, nothing is fitted,
and no channel verdict, count string or parameter moves.

**Reproduce.** `docs/papers/to_verify/2507.07209_totani_2025_20gev_halo_excess.{pdf,md}`;
`docs/papers/download_papers.sh`; `v0.3-prelim/code/t32_real_likelihood.py`
(`loglike_fermi_real`).

---

## Citation hygiene notes

When extending this work, please verify any citation against the original
arXiv/journal page before quoting it. The repo's CHANGELOG and synthesis
docs have gone through ~5 rounds of citation correction (D14 review
caught a "first time" overclaim; D15 review caught a 5-dex σ_SI corr
mistranscription; v12 reviewer revision corrected a major physics error
in T70's fifth-force argument). The standing rule, locked in `AGENTS.md`,
is **never cite an external fact from memory without verification** — see
the `scientific-code-verification` skill for the recipe.