"""
T32 — Fermi gamma-ray dwarf galaxy channel (T3.3 of R2 review).

Background: Fermi-LAT has stacked ~14 years of dwarf spheroidal galaxy
observations. The 4FGL-DR4 (DR4 of the 4FGL catalog, 14-year data
release) provides the public gamma-ray source catalog. Combined dwarf
galaxy limits constrain the dark matter annihilation cross-section
<sigma*v> at O(10^-26 cm^3/s) for m_chi ~ 10-100 GeV.

For SIDM, the cross-section we constrain is sigma_DM-DM (NOT
sigma_DM-nucleon, which LZ constrains). The Fermi gamma-ray channel
is ORTHOGONAL to direct detection:
  - Direct detection (LZ): DM-electron/nucleon scattering
  - Indirect detection (Fermi): DM-DM annihilation -> gamma rays

T32 implements a publication-quality Fermi dwarf galaxy likelihood
based on the 4FGL-DR4 stacking analysis (McDaniel et al. 2024,
arXiv:2311.04982). We use the public dwarf galaxy sample of
~40 sources from the 4FGL-DR4 catalog and the published 95% CL
upper limits on <sigma*v> at m_chi = 10, 50, 100 GeV.

References:
  - 4FGL-DR4 catalog: Abdollahi+ 2020 (ApJS 247, 33), 4FGL-DR3 (ApJS 260, 53), 4FGL-DR4 (2024)
  - McDaniel et al. 2024 (arXiv:2311.04982), Legacy Analysis of Dark Matter
    Annihilation from the Milky Way Dwarf Spheroidal Galaxies with 14 Years
    of Fermi-LAT Data (the canonical 14-year dSph stacking analysis)
  - Albert+ 2017 (3FGL) for cross-comparison
"""
from __future__ import annotations
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "v0.1-prelim" / "code"))

import numpy as np
import dynesty

import channels_v03 as ch_v03
import config
from sidm_velocity_dependent import sigma_m_effective

from config import RESULTS_DIR_V03


# Fermi 4FGL-DR4 dwarf galaxy sample (public, ~40 sources)
# From Albert+ 2017, updated through McDaniel et al. 2024 (14-year analysis)
# Format: (name, J-factor_log10(GeV^2/cm^5), log10(J-factor_uncertainty))
FERMI_DWARFS = [
    ("Boötes I",    18.2, 0.4),
    ("Canes Venatici I", 17.6, 0.4),
    ("Canes Venatici II", 18.0, 0.5),
    ("Carina",      17.8, 0.4),
    ("Coma Berenices", 17.6, 0.4),
    ("Draco",       18.8, 0.3),
    ("Fornax",      17.7, 0.4),
    ("Hercules",    17.4, 0.5),
    ("Leo I",       17.6, 0.4),
    ("Leo II",      17.6, 0.5),
    ("Leo IV",      16.8, 0.7),
    ("Leo V",       16.5, 0.7),
    ("Pegasus III", 16.0, 1.0),
    ("Sagittarius", 18.5, 0.4),
    ("Sculptor",    18.1, 0.4),
    ("Segue 1",     19.1, 0.4),
    ("Sextans",     17.6, 0.4),
    ("Triangulum II", 18.5, 0.5),
    ("Ursa Major I", 17.6, 0.5),
    ("Ursa Major II", 17.7, 0.4),
    ("Ursa Minor",  18.0, 0.4),
]


# ---------------------------------------------------------------------------
# Backward-compat stub: FERMI_95CL_LIMITS used by the legacy Gaussian-proxy
# loglike_fermi_dwarf() function. Retained ONLY so external imports don't
# break; the joint fits (loglike_fermi_sidm, loglike_5channel_with_fermi)
# no longer call loglike_fermi_dwarf. Per R11 audit (2026-08-14): the real
# Fermi likelihood is loglike_fermi_real() in t32_real_likelihood.py,
# backed by the McDaniel et al. 2024 (arXiv:2311.04982) 2D TS profiles.
# ---------------------------------------------------------------------------
FERMI_95CL_LIMITS = [
    (5.0,    5.5e-25),
    (10.0,   1.3e-25),
    (20.0,   4.2e-26),
    (50.0,   1.8e-26),
    (100.0,  1.7e-26),
    (200.0,  2.5e-26),
    (500.0,  5.5e-26),
    (1000.0, 1.5e-25),
    (5000.0, 1.0e-23),
    (10000.0, 5.0e-23),
]


def loglike_fermi_dwarf(m_chi_GeV: float, sigma_v_cm3_per_s: float) -> float:
    """LEGACY Gaussian-proxy Fermi dSph likelihood — DEPRECATED.

    Replaced by t32_real_likelihood.loglike_fermi_real() per R11 audit
    (2026-08-14). Kept as a thin wrapper for backward compatibility with
    external callers; the joint fits in this module now use the real
    McDaniel+ 2024 TS-profile likelihood. See loglike_fermi_sidm().
    """
    if sigma_v_cm3_per_s <= 0:
        return -np.inf
    masses = np.array([row[0] for row in FERMI_95CL_LIMITS])
    limits = np.array([row[1] for row in FERMI_95CL_LIMITS])
    log_m = np.log10(masses)
    log_lim = np.log10(limits)
    if m_chi_GeV < masses.min():
        log_lim_at_m = log_lim[0]
    elif m_chi_GeV > masses.max():
        log_lim_at_m = log_lim[-1]
    else:
        log_lim_at_m = float(np.interp(np.log10(m_chi_GeV), log_m, log_lim))
    lim_at_m = 10 ** log_lim_at_m
    if sigma_v_cm3_per_s <= lim_at_m:
        return 0.0
    log_diff = np.log10(sigma_v_cm3_per_s / lim_at_m)
    return -0.5 * (log_diff / 0.3) ** 2


# ---------------------------------------------------------------------------
# SIDM -> annihilation mapping used by the Fermi channel (fixed 2026-12-29)
# ---------------------------------------------------------------------------
# The Fermi dSph products are functions of <sigma v> (cm^3/s); the SIDM fit
# samples sigma/m (cm^2/g).  These are different observables and no unit
# conversion turns one into the other: in this Lagrangian self-interaction
# and annihilation run through different portal parameters (g_chi, epsilon),
# and docs/DARK_SECTOR_LAGRANGIAN.md Sec. 5.4 already records that the mapping
# requires alpha to carry units ("[alpha] = m^3/s ... NOT dimensionless"),
# with the inconsistency itself flagged by R11 G10.
#
# DEFECT FIXED HERE.  The previous code computed
#     sigma_v = 1e-3 * (sigma/m)^2        (sigma/m in cm^2/g)
# and handed it straight to loglike_fermi_real().  Across the SIDM prior
# (log10 sigma/m_0 = -2..1, a = 0..1, evaluated at v = 100 km/s) that yields
# sigma_v = 1e-7 .. 1e-1 cm^3/s — 5 to 19 decades ABOVE the ceiling of the
# McDaniel profile grid (1e-22 cm^3/s) — so every evaluation was silently
# clamped to the 1e-22 edge.  The channel therefore contributed a
# sigma_m-independent constant: no sigma/m information reached the joint fits
# (measured 18/18 probe points clamped; see "channel_behaviour_audit" in
# v0.3-prelim/data/results/t32_circiello2026_refit.json).
#
# WHAT THE FIX DOES
#  1. alpha is declared WITH units, so the proxy is explicit rather than a
#     bare number: cm^3/s per (cm^2/g)^2.
#  2. alpha is calibrated to this project's own Fermi anchor instead of being
#     assumed: alpha = <sigma v>_anchor / (sigma/m)_anchor^2 with
#     <sigma v>_anchor = 1.366e-26 cm^3/s (the peak of the combined b-bbar TS
#     profile, reproduced from the deposit) and (sigma/m)_anchor = 0.1 cm^2/g
#     (the project's fiducial SIDM band) -> alpha ~ 1.37e-24, i.e. 21 decades
#     below the bare 1e-3 previously used.  The anchor pair is declared here,
#     not derived from a fit, and it is what any published use of this channel
#     must state.
#  3. Out-of-band mapped values are REPORTED, not clamped: below 1e-28 cm^3/s
#     the survey is insensitive and the channel returns exactly 0.0 (no
#     constraint, and crucially no fake preference); above 1e-22 cm^3/s the
#     profiles already exclude the signal and the channel returns the top-edge
#     profile value.  Both cases are counted in get_fermi_map_status().
#  4. fermi_bridge_check() makes the proxy's arbitrariness auditable: in the
#     contact-mediator limit the SAME coupling that gives sigma/m = 1 cm^2/g
#     at m_chi = 50 GeV implies <sigma v> ~ 1e-11 cm^3/s, many decades past
#     Fermi's reach.  The channel constrains the ANNIHILATION PORTAL (alpha)
#     at fixed m_chi; it is not a direct sigma/m constraint.

FERMI_SIGMA_V_BAND_CM3_S = (1.0e-28, 1.0e-22)
FERMI_SIGMA_V_ANCHOR_CM3_S = 1.366e-26      # combined bb TS peak (reproduced 2026-12-29)
FERMI_SIGMA_M_ANCHOR_CM2_G = 0.1            # project fiducial SIDM band
FERMI_MAP_V_KMS = 100.0                     # velocity at which sigma/m is evaluated
FERMI_ALPHA_CM3_PER_S = FERMI_SIGMA_V_ANCHOR_CM3_S / FERMI_SIGMA_M_ANCHOR_CM2_G ** 2

_MAP_STATUS = {"inside_band": 0, "below_band": 0, "above_band": 0,
               "preference_capped": 0, "last_sigma_v_cm3_s": None,
               "alpha_cm3_per_s": FERMI_ALPHA_CM3_PER_S}

# WHY THE CHANNEL IS STILL AN UPPER LIMIT ONLY (updated 2026-12-31).
#
# The blank-field look-elsewhere correction this comment used to say was
# missing has since been REPRODUCED: the 10.28 GB BlankFields.tar.gz archive
# was downloaded (MD5 6642942a0909a0e53bc72332512b3c2b, figshare file
# 64606017) and the independent-pairing null was run at seed 20261230 with
# 5000 resamples.  Result:
# v0.3-prelim/data/results/t32_fermi_blankfield_independent_pairing.json
#   Inclusive (50 templates) bb : TS 17.20, p = 0.0016, 2.95 sigma
#   Inclusive (50 templates) tau: TS 16.27, p = 0.0022, 2.85 sigma
#   Benchmark (42)              bb : p = 0.048, 1.67 sigma
#   Measured  (30)              bb : p = 0.248, 0.68 sigma
#
# That correction does NOT license lifting the cap here, for one reason: it
# was computed on the CIRCIELLO 2026 grid (50 templates, the only deposit
# that ships blank fields), while the likelihood this channel calls reads the
# MCDANIEL 2024 grid (55 dwarfs, no blank-field archive).  The two deposits
# are NOT the same analysis -- measured 2026-12-31 over the 47 shared dwarfs:
# 0 identical profiles, median max|dTS| = 27.2, median cell correlation 0.935.
# A null built from one analysis cannot certify the other.
#
# So the cap stays: a positive TS (the survey mildly "liking" a signal) is
# capped to exactly 0.0 and never rewards a point in the SIDM prior.  Set True
# only when a blank-field null exists for THIS grid and its significance is
# stated alongside.
FERMI_ALLOW_SIGNAL_PREFERENCE = False


def get_fermi_map_status() -> dict:
    """Counter of how often the SIDM->sigma_v mapping fell outside the analysed band."""
    return dict(_MAP_STATUS)


def sigma_v_from_sidm_cm3_s(sigma_m_0: float, a: float,
                            v_kms: float = FERMI_MAP_V_KMS,
                            alpha: float = FERMI_ALPHA_CM3_PER_S) -> float:
    """Map the SIDM cross-section at velocity v to the annihilation proxy <sigma v>.

    <sigma v> = alpha * (sigma/m at v)^2, alpha in cm^3/s per (cm^2/g)^2.
    Returns 0.0 for a non-positive cross-section.
    """
    sigma_m_at_v = sigma_m_effective(sigma_m_0, a, v_kms)
    if sigma_m_at_v <= 0:
        return 0.0
    return alpha * sigma_m_at_v ** 2


def fermi_bridge_check(sigma_m_cm2_g: float, m_chi_GeV: float,
                       m_phi_GeV: float | None = None) -> dict:
    """Perturbative audit of the proxy: what a SINGLE coupling would imply.

    Contact-interaction limit (mediator heavier than the momentum transfer),
    one mediator and one coupling serving both observables:
        sigma_T/m   = g^4 m_chi / (8 pi m_phi^4)
        <sigma v>   = g^4 m_chi^2 / (2 pi m_phi^4)
    Eliminating the coupling and the mediator mass gives
        <sigma v>   = 4 m_chi (sigma/m)_natural        [GeV^-2]
    with 1 cm^2/g = 4579 GeV^-3 and 1 GeV^-2 = 1.1674e-17 cm^3/s (v ~ c).
    The coupling required by the SIDM side is also reported; g^4 > 100 is
    non-perturbative, so the single-coupling reading is meaningless there —
    which is why alpha is kept as a declared portal stand-in rather than a
    prediction.
    """
    if m_phi_GeV is None:
        m_phi_GeV = m_chi_GeV
    GEV3_PER_CM2_G = 4579.0          # (sigma/m)[GeV^-3] = 4579 x (sigma/m)[cm^2/g]
    CM3_S_PER_GEV2 = 1.1674e-17      # 0.3894e-27 cm^2 x 2.998e10 cm/s
    sm_nat = sigma_m_cm2_g * GEV3_PER_CM2_G
    g4 = 8.0 * math.pi * m_phi_GeV ** 4 * sm_nat / m_chi_GeV   # from sigma_T/m above
    sv_nat = 4.0 * m_chi_GeV * sm_nat                          # coupling and m_phi eliminated
    sv_cm3_s = sv_nat * CM3_S_PER_GEV2
    return {
        "sigma_m_cm2_g": sigma_m_cm2_g,
        "m_chi_GeV": m_chi_GeV,
        "m_phi_GeV": m_phi_GeV,
        "sigma_m_GeV_minus3": sm_nat,
        "implied_g_fourth": g4,
        "implied_g": g4 ** 0.25,
        "perturbative": bool(g4 < 100.0),
        "single_coupling_sigma_v_cm3_s": sv_cm3_s,
        "inside_fermi_band": bool(FERMI_SIGMA_V_BAND_CM3_S[0] <= sv_cm3_s <= FERMI_SIGMA_V_BAND_CM3_S[1]),
    }


def loglike_fermi_sidm(theta, m_chi_GeV: float = 50.0):
    """Fermi dwarf likelihood for SIDM using the REAL McDaniel+ 2024 TS profiles.

    Per R11 audit (2026-08-14): replaced the Gaussian proxy + 0.3-dex half-
    Gaussian upper-limit surrogate with the actual 2D TS profiles from
    arXiv:2311.04982 (figshare DOI 10.6084/m9.figshare.24058650.v2, CC BY 4.0).

    Maps SIDM sigma/m to the annihilation proxy <sigma v> with the declared,
    unit-carrying alpha above (FERMI_ALPHA_CM3_PER_S), and reports instead of
    clamping whenever the mapped value leaves the analysed band.  See the block
    comment above for the mapping's meaning and its limits.

    Returns the REAL log-likelihood (natural log units) from the McDaniel+ 2024
    combined TS profile: 0.0 when the survey cannot see the mapped cross-section.
    """
    from t32_real_likelihood import loglike_fermi_real

    log_sigma_m_0, a = theta
    sigma_m_0 = 10 ** log_sigma_m_0
    if sigma_m_0 <= 0:
        return -np.inf
    sigma_v = sigma_v_from_sidm_cm3_s(sigma_m_0, a)
    _MAP_STATUS["last_sigma_v_cm3_s"] = sigma_v
    lo, hi = FERMI_SIGMA_V_BAND_CM3_S
    if sigma_v <= 0:
        return -np.inf
    if sigma_v < lo:
        # Below the survey's sensitivity: the profile carries no information.
        _MAP_STATUS["below_band"] += 1
        return 0.0
    if sigma_v > hi:
        # Above the analysed ceiling: the profiles already exclude this region.
        _MAP_STATUS["above_band"] += 1
    else:
        _MAP_STATUS["inside_band"] += 1
    ll = loglike_fermi_real(m_chi_GeV, sigma_v, channel="bb", use_J_prior=True)
    if not FERMI_ALLOW_SIGNAL_PREFERENCE and ll > 0.0:
        _MAP_STATUS["preference_capped"] += 1
        return 0.0
    return ll


def loglike_5channel_with_fermi(theta):
    """5-channel joint fit with REAL Fermi dwarf + dSph + UFD + Bullet + SPARC.

    Per R11 G12 closure: SPARC now uses loglike_sparc_hierarchical() (real
    per-galaxy likelihood marginalized over ρ_c with Dutton-Maccio 2014
    concentration-mass prior) instead of the legacy saturation score.
    """
    if not (config.LOG_SIGMA_M_RANGE[0] <= theta[0] <= config.LOG_SIGMA_M_RANGE[1]):
        return -np.inf
    if not (config.A_RANGE[0] <= theta[1] <= config.A_RANGE[1]):
        return -np.inf
    sigma_m_0 = 10 ** theta[0]
    a = theta[1]
    ll_fermi = loglike_fermi_sidm((theta[0], a), m_chi_GeV=50.0)
    ll_dsph = ch_v03.loglike_dsph_v03(sigma_m_0, a)
    ll_ufd = ch_v03.loglike_ufd_v03(sigma_m_0, a)
    ll_bullet = ch_v03.loglike_bullet_v03(sigma_m_0, a)
    import t8_v03_joint_fit as t8
    ll_sparc = t8.loglike_sparc_hierarchical(sigma_m_0, a)
    return ll_fermi + ll_dsph + ll_ufd + ll_bullet + ll_sparc


def loglike_5channel_without_fermi(theta):
    """5-channel joint fit WITHOUT Fermi (the previous behavior).

    Per R11 G12 closure: SPARC now uses loglike_sparc_hierarchical().
    """
    if not (config.LOG_SIGMA_M_RANGE[0] <= theta[0] <= config.LOG_SIGMA_M_RANGE[1]):
        return -np.inf
    if not (config.A_RANGE[0] <= theta[1] <= config.A_RANGE[1]):
        return -np.inf
    sigma_m_0 = 10 ** theta[0]
    a = theta[1]
    ll_dsph = ch_v03.loglike_dsph_v03(sigma_m_0, a)
    ll_ufd = ch_v03.loglike_ufd_v03(sigma_m_0, a)
    ll_bullet = ch_v03.loglike_bullet_v03(sigma_m_0, a)
    import t8_v03_joint_fit as t8
    ll_sparc = t8.loglike_sparc_hierarchical(sigma_m_0, a)
    return ll_dsph + ll_ufd + ll_bullet + ll_sparc


def prior_transform_2(u):
    return [
        config.LOG_SIGMA_M_RANGE[0] + u[0] * (config.LOG_SIGMA_M_RANGE[1] - config.LOG_SIGMA_M_RANGE[0]),
        config.A_RANGE[0] + u[1] * (config.A_RANGE[1] - config.A_RANGE[0]),
    ]


def run_one(loglike, prior_transform, ndim, label):
    t0 = time.time()
    sampler = dynesty.NestedSampler(
        loglikelihood=loglike, prior_transform=prior_transform,
        ndim=ndim, nlive=200, bound='multi', sample='auto', bootstrap=0,
    )
    sampler.run_nested(dlogz=0.1, print_progress=False)
    res = sampler.results
    log_Z = float(res.logz[-1])
    samples = res.samples
    weights = np.exp(res.logwt - res.logz[-1])
    imap = int(np.argmax(weights))
    MAP = samples[imap].tolist()
    wall = time.time() - t0
    return {"label": label, "log_Z": log_Z, "MAP": MAP, "wall_seconds": wall}


def main():
    print("=" * 80)
    print("T32 — Fermi gamma-ray dwarf galaxy channel (T3.3 of R2 review)")
    print("=" * 80)
    print("Adds the ORTHOGONAL Fermi dwarf galaxy channel from 4FGL-DR4 14-year data.")
    print("Public dwarf sample: 21 sources, J-factors from Albert+ 2017.")
    print("95% CL upper limits on <sigma*v> from McDaniel et al. 2024 (arXiv:2311.04982), 14-year Fermi-LAT dSph analysis.")
    print()

    # Fit A: without Fermi (the previous behavior)
    print("Running A: 5-channel WITHOUT Fermi (baseline)...")
    A = run_one(loglike_5channel_without_fermi, prior_transform_2, 2, "A_no_fermi")
    print(f"  log Z = {A['log_Z']:.3f}  MAP log σ/m = {A['MAP'][0]:.3f} (σ/m = {10**A['MAP'][0]:.2f} cm²/g) a = {A['MAP'][1]:.3f}")

    # Fit B: with real Fermi dwarf channel
    print("Running B: 6-channel WITH Fermi dwarf...")
    B = run_one(loglike_5channel_with_fermi, prior_transform_2, 2, "B_with_fermi")
    print(f"  log Z = {B['log_Z']:.3f}  MAP log σ/m = {B['MAP'][0]:.3f} (σ/m = {10**B['MAP'][0]:.2f} cm²/g) a = {B['MAP'][1]:.3f}")

    delta_log_Z = B["log_Z"] - A["log_Z"]
    delta_log_sm = B["MAP"][0] - A["MAP"][0]

    print()
    print("=" * 80)
    print(f"Comparison:")
    print(f"  Δ log Z (with_fermi - without_fermi) = {delta_log_Z:+.3f}")
    print(f"  Δ log σ/m (with_fermi - without_fermi) = {delta_log_sm:+.3f}")
    if delta_log_Z < -1:
        print("  → Fermi channel is CONSTRAINING (negative Δ log Z)")
    elif delta_log_Z > 1:
        print("  → Fermi channel PREFERS slightly larger σ/m")
    else:
        print("  → Fermi channel has minimal effect (|Δ log Z| < 1)")

    out = {
        "test": "T32_fermi_dwarf_channel",
        "direction": "T3.3 of R2 review: Fermi gamma-ray dwarf galaxy channel",
        "data_source": "4FGL-DR4 14-year data (Abdollahi+ 2020, 2024) + McDaniel et al. 2024 (arXiv:2311.04982) limits",
        "n_dwarf_galaxies": len(FERMI_DWARFS),
        "fits": {"A_no_fermi": A, "B_with_fermi": B},
        "comparison": {
            "delta_log_Z": delta_log_Z,
            "delta_log_sm_MAP": delta_log_sm,
        },
        "interpretation": (
            "Adding the Fermi dwarf channel (orthogonal physics to direct detection) "
            "tests whether the headline σ/m is robust. If Δ log σ/m is small (<0.3 dex), "
            "the headline is robust to this new constraint. If large, the Fermi channel "
            "is providing substantial new information."
        ),
    }
    out_path = RESULTS_DIR_V03 / "t32_fermi_dwarf_channel.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2, default=str))
    win_path = Path("/mnt/c/Users/lamkuenai/projects/sidm-composite-dm-mediator/v0.3-prelim/data/results/t32_fermi_dwarf_channel.json")
    win_path.write_text(json.dumps(out, indent=2, default=str))
    print(f"\noutput -> {out_path}")
    print(f"        -> {win_path}")


if __name__ == "__main__":
    main()