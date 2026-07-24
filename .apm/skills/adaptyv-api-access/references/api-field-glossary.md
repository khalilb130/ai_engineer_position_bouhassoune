# API field glossary

The subset of `schema_api` fields this project reads. All from the real Adaptyv
Foundry OpenAPI spec (`schema_api` at the repo root).

## AffinityResult

| Field | Type | Meaning |
|-------|------|---------|
| `sequence` | SequenceEntry | The antibody sequence evaluated (`name`, `aa_string`, `control`). |
| `binding` | string? | Rolled-up call: `"true"`/`"false"`/`"unknown"`/`"in_progress"`. |
| `binding_strength` | string | `"strong"`/`"medium"`/`"weak"`/`"none"`/`"unknown"`. |
| `fit_quality` | string? | `"good"`/`"medium"`/`"poor"`. |
| `kd_app` | KineticInterval? | Apparent KD (M) with 95% CI (`value`, `ci_low?`, `ci_high?`). |
| `kd_mean` | number? | Mean KD (M) across strong-binding replicates. |
| `kd_log_std` | number? | Log-scale std of KD across replicates. |
| `performance` | map | control-name → `"better"`/`"worse"`/null. |
| `expression` | string? | `"high"`/`"medium"`/`"low"`. |
| `replicates` | AffinityReplicate[] | Per-replicate measurements. |

## ThermostabilityResult

| Field | Type | Meaning |
|-------|------|---------|
| `sequence_id` | uuid | Identifier for this readout. |
| `sequence_name` | string? | Sample/construct name. |
| `tm` | number? | Melting temperature (°C) from the 350/330nm ratio. |
| `onset_pts_for_ratio` | number[] | Onset temp (°C) of each unfolding transition. |
| `inflection_pts_for_ratio` | number[] | Inflection temp (°C) of each transition. |

## KineticInterval

`{value, ci_low?, ci_high?}` — a point estimate and its 95% CI. `ci_low`/`ci_high`
are absent when the fit yielded no finite bounds.
