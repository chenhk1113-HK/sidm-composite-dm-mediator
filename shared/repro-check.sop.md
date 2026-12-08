---
sop_version: "0.3"
id: repro-check
kind: sub
title: Reproducibility Check
triggers: [repro, reproducibility, seed, environment]
gate: auto
inputs: []
outputs: [repro_manifest]
---

# Reproducibility Check

## Purpose
Capture everything needed to reproduce the experiment later.

## Steps
1. Record current git commit hash (or note if dirty working tree) from `@project`.
2. Capture Python / package versions (or conda/pixi lockfile hash).
3. Record random seeds used. For a SAMPLED run this is mandatory and must be the
   integer actually passed to `numpy.random.default_rng` — not a narration of one.
   A deterministic verification may record `seed: null`, but MUST say why.
4. Note hardware context (GPU model, driver, relevant env vars).
5. Write a compact `repro_manifest.json` to `@outputs/repro_manifest.json`.

## Success Criteria
- Commit hash recorded
- Seed values explicit
- Environment snapshot created

## Notes
- Prefer deterministic seeds.
- If working tree is dirty, warn clearly but do not block unless critical.

## Field Notes
<!-- Agent may append verified lessons here -->
[verified: 2026-12] SIDM runs use dynesty with `np.random.default_rng(seed)` — record the seed in results JSON.
[verified: 2026-12] Windows science env is `C:\Python314\python.exe` (3.14.5, numpy/scipy/pandas/astropy/emcee/dynesty); WSL science env is `~/wimpy/bin/python` (3.12.13, +camb/cobaya). Always record which interpreter ran.
[verified: 2026-12] Hermes agent venv (Python 3.14.9) has numpy ONLY — never run science scripts there.
[verified: 2026-12] For dynesty, `rstate=np.random.default_rng(seed)` is the pinning point (dynesty 3.0 sampler.py). A global `np.random.seed()` is NOT sufficient on its own and is not what makes the run repeatable.
- [verified: 2026-12] **budget-truncated sampler must not publish an interval**: dynesty run_nested(maxcall=N) returns SILENTLY when the budget is exhausted. A truncated run has importance weights collapsed onto a few points (measured: ESS 1.07, one sample carried 96.4% of the weight), so the weighted 16/84 percentile is a point dressed as an interval. Gate on BOTH ncall < maxcall AND ESS = 1/sum(w^2) >= 30 before publishing any credible interval; otherwise write null + NOT_EARNED.
- [verified: 2026-12] **repeatability on a truncated run is not convergence**: The three-run seed proof passed while BOTH budgets truncated (maxcall 12000 -> ESS 1.07; maxcall 120000 -> ESS 1.023). Same seed hits the same truncation point, so 'same seed reproduces log Z to 12 dp' holds even when the value is unconverged. Two truncated budgets differed by 43 log-units (-60.65 vs -17.66) - that gap shows truncated log Z is unstable, NOT that -17.66 is right. Never cite a log Z or posterior from a run whose convergence gate failed, no matter how well it reproduces.
