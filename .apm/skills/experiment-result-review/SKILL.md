---
name: experiment-result-review
description: >-
  Review an Adaptyv Foundry experiment's results (affinity or thermostability),
  flag anomalies against documented heuristics, and produce a markdown report.
  Use when a scientist asks to review, sanity-check, or summarize experiment
  results, or asks "what looks off in experiment X?".
---

# Experiment result review

Reviews the results of an Adaptyv Foundry experiment and produces a markdown
report flagging anomalies. Anomaly detection is **deterministic** (fixed rules in
`analysis.py`); the language model only narrates the structured findings.

## How to run

Deterministic review of a specific experiment (no LLM retrieval needed):

```bash
python -m adaptyv_review_agent review --experiment-id <uuid>
```

Free-text request (the agent picks the relevant experiment via the API, then
reviews it):

```bash
python -m adaptyv_review_agent review --query "review this week's affinity experiments"
```

Reports are written to `reports/<experiment-id>.md`.

## What gets flagged

**Affinity** — weak/no binding (`binding_strength` in weak/none, or `binding` =
false), poor fit quality, a `kd_app` confidence interval spanning >10x, high
`kd_log_std` across replicates, performance worse than a positive control, and low
expression.

**Thermostability** — a missing Tm, a Tm far below the experiment's mean (or an
absolute floor for a single readout), a borderline Tm, and multiple unfolding
transitions (possible multi-domain or aggregation).

See `references/anomaly-heuristics.md` for the exact thresholds and the schema
fields each rule reads.

## Configuration

Set `ADAPTYV_BASE_URL` / `ADAPTYV_API_TOKEN` for the Foundry API (default: local
mock) and `MISTRAL_API_KEY` for the narration step. Copy `.env.example` to `.env`.
