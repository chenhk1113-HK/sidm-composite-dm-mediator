---
sop_version: "0.3"
id: writeup
kind: sub
title: Experiment Write-up
triggers: [writeup, summary, results, report]
gate: checkpoint
inputs: [hypothesis]
outputs: [results_summary, metrics_json, next_actions]
---

# Experiment Write-up

## Purpose
Turn raw experiment output into a concise, actionable summary.

## Steps
1. Extract key metrics from `@outputs/metrics.json` and compare against `hypothesis` / baseline.
2. Write a short `results_summary.md` to `@outputs/results_summary.md` containing:
   - What was tested
   - Key numbers
   - Whether hypothesis was supported / rejected / inconclusive
   - Notable surprises or failures
3. Produce clean `metrics.json` at `@outputs/metrics.json`.
4. List 2–5 concrete next actions (ordered by priority).

## Style Rules
- Be concise and factual.
- Prefer tables or bullet points over long prose.
- Explicitly state confidence / limitations.

## Gate
- `checkpoint`: pause for human review if results are surprising or will influence major next steps.

## Field Notes
<!-- Agent may append verified lessons here -->
[verified: 2026-12] SIDM record rounds require: seed, credible intervals, posterior samples count, log Z, and cross-validation vs published values.
[verified: 2026-12] Always run arithmetic checks (rule 28) before claiming quantitative results: sanity-check vs known system, unit consistency, physics consistency (timescale ≥ crossing time, probabilities ∈ [0,1]).
[verified: 2026-12] Use ASCII `10^-N` not unicode superscripts in any output destined for PDF/Telegram/shared docs (rule 27).
- [verified: 2026-12] **f_H_int convention is load-bearing**: T207 SPARC verification only reproduces paper section 9.11 under f_H_int = 0.5*(f_H_cf+f_H_cc). Using the paper headline f_H directly gives a 0.9-3.0 log-unit gap (borrowed -1.79, yang -0.90, t202 -2.96, priored -1.59). State the convention explicitly wherever these numbers are quoted.
