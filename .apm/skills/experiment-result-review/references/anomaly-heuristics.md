# Anomaly heuristics

Every rule below is implemented in `src/adaptyv_review_agent/analysis.py` and
covered by a fixture in `evals/fixtures/`. Severities: `critical`, `warning`, `info`.

## Affinity (`AffinityResult`)

| Rule | Condition | Severity | Source field(s) |
|------|-----------|----------|-----------------|
| `weak_or_no_binding` | `binding_strength` in {`weak`, `none`} | critical | `binding_strength` |
| `no_binding` | `binding` == `"false"` | critical | `binding` |
| `poor_fit_quality` | `fit_quality` == `"poor"` | warning | `fit_quality` |
| `wide_kd_confidence_interval` | `kd_app.ci_high / kd_app.ci_low` > 10 | warning | `kd_app` (KineticInterval) |
| `high_kd_variability` | `kd_log_std` > 1.0 | warning | `kd_log_std` |
| `worse_than_control` | any `performance[control]` == `"worse"` | warning | `performance` |
| `low_expression` | `expression` == `"low"` | info | `expression` |

## Thermostability (`ThermostabilityResult`)

The experiment's reference Tm is the mean of the non-null `tm` values across its
readouts; thresholds fall back to absolute values when only one readout exists.

| Rule | Condition | Severity | Source field(s) |
|------|-----------|----------|-----------------|
| `missing_tm` | `tm` is null | critical | `tm` |
| `low_tm` | `tm` < reference_mean − 10 (floor 40°C) | critical | `tm` |
| `borderline_tm` | reference_mean − 10 ≤ `tm` < reference_mean − 5 (45°C) | warning | `tm` |
| `multiple_unfolding_transitions` | `len(inflection_pts_for_ratio)` > 1 | info | `inflection_pts_for_ratio` |

Each `Finding` carries `sequence_name`, `assay`, `severity`, `rule`, `message`,
and an `evidence` dict holding the exact source field/value it fired on, so the
report and the LLM narration never re-derive numbers.
