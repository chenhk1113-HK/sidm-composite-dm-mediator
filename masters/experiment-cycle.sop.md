---
sop_version: "0.3"
id: experiment-cycle
kind: master
title: SIDM Experiment Cycle
triggers: [experiment, ablation, sweep, record round, channel test]
gate: checkpoint
inputs: [hypothesis, config_overrides]
outputs: [results_summary, metrics_json, repro_manifest, next_actions]
units:
  - use: sop://shared/data-integrity
  - use: sop://shared/repro-check
  - use: sop://shared/writeup
    bind:
      hypothesis: "hypothesis"
resources:
  - name: gpu
    isolation: dedicated_slot
  - name: dynesty_sampler
    mutex: dynesty
---

# SIDM Experiment Cycle

## Purpose
Orchestrate a full SIDM experiment cycle: data integrity → reproducibility capture → run experiment → write up results. This master SOP composes three shared Sub-SOPs and adds SIDM-specific experiment execution steps.

## Workflow

### Phase 1: Data Integrity (auto gate)
**Unit:** `sop://shared/data-integrity`
- Input: `data_path` = `@data`
- Verifies all required halo catalogs, reference tables, and config files are present and uncorrupted.
- On failure → blocked, do not proceed.

### Phase 2: Reproducibility Capture (auto gate)
**Unit:** `sop://shared/repro-check`
- Inputs: `code_path` = `@project`, `data_path` = `@data`
- Records git commit, Python package versions, random seeds, hardware context.
- Outputs `repro_manifest.json` to `@outputs/repro_manifest.json`.

### Phase 3: Experiment Execution (checkpoint gate)
**This master SOP's core execution — not a shared unit**

Phase 3 has TWO modes. Pick by whether the experiment draws random numbers:

**Mode A — deterministic verification** (no RNG; e.g. `t207_sparc_verification.py`)
- Record `seed: null` in the manifest WITH a one-line reason.
- Re-derivation is exact; no seed discipline to enforce.

**Mode B — sampled run** (dynesty / emcee / bootstrap / Monte Carlo)
- MUST record the seed integer that was actually passed to `numpy.random.default_rng`
  (dynesty: `rstate=`). A seed that is narrated but not passed is a contract violation.
- MUST publish an interval from the actual sample distribution (16th/84th percentile,
  weighted for dynesty importance weights) — never a bare point estimate.
- MUST state `n_samples`, `log Z` (if nested), and the sampler's options.
- SHOULD prove the seed is load-bearing: same seed reproduces byte-identically, a
  different seed changes the draw. A seed that changes nothing is decoration.

1. **Configure**: Apply `config_overrides` to experiment config (e.g., `config.py` or Snakefile params).
2. **Run**: Execute the experiment pipeline:
   - For dynesty MCMC: `python -m scripts.run_dynesty --seed <seed> --nlive <nlive> --outdir @outputs/<run_id>`
   - For channel tests: `python -m scripts.test_channel --config @project/config.py`
   - For sweeps: `snakemake --cores all --configfile @project/config.yaml`
3. **Capture**: Ensure outputs include:
   - Posterior samples (HDF5/JSON)
   - `metrics.json` with: seed, log Z, n_samples, credible intervals, cross-validation vs published
   - `run.yaml` resume state (via `sop-md init-run`)
4. **Gate**: `checkpoint` — human reviews `metrics.json` before write-up.

### Phase 4: Write-up (checkpoint gate)
**Unit:** `sop://shared/writeup`
- Inputs: `results_raw` = `@outputs`, `metrics` = `@outputs/metrics.json`, `hypothesis` = `inputs.hypothesis`
- Produces: `results_summary.md`, `metrics.json` (cleaned), `next_actions` list.
- Gate: `checkpoint` — human review if results are surprising or influence major next steps.

## Success Criteria
- All three shared units pass their gates.
- Experiment produces valid posterior / metrics with recorded seed.
- `repro_manifest.json` and `results_summary.md` written to `@outputs/`.
- `trails.log` updated with routing outcomes for each external target (HPC queue, GPU, data endpoints).

## Failure Handling
- Phase 1/2 failure → blocked, fix data/repro before continuing.
- Phase 3 failure → record `x` or `~` in `trails.log` for failed target (HPC, GPU, endpoint), surface error, do not proceed to write-up.
- Phase 4 failure → results exist but not summarized; human must manually write up.

## Field Notes
<!-- Agent may append verified lessons here -->
[verified: 2026-12] Dynesty runs on Windows use `C:\Python314\python.exe` (not Hermes venv). WSL runs use `~/wimpy/bin/python`. Record interpreter in repro_manifest.
[verified: 2026-12] SIDM badge guard (F36-F40) validates: seed recording, evidence traceability, no production writes in tests, no git-ignored inputs, drift guard. Run `uvx sop-md validate-graph .` before committing.
[verified: 2026-12] For multi-seed runs: each seed gets its own `run.yaml` via `sop-md init-run experiment-cycle.sop.md --name seed-<N>`.