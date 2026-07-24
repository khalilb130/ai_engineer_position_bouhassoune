---
name: adaptyv-api-access
description: >-
  Developer reference for calling the Adaptyv Foundry API from this project —
  auth, base-URL swapping (mock vs real), the shared pagination envelope, and the
  ResultSummary discriminator. Use when extending the client, adding a new tool,
  or wiring the agent to real Foundry credentials.
---

# Adaptyv Foundry API access

How this project talks to the Adaptyv Foundry API. The client lives in
`src/adaptyv_review_agent/client.py`; the agent tools that wrap it are in
`tools.py`.

## Auth & base URL

- `ADAPTYV_API_TOKEN` — bearer token (`Adaptyv Biscuits v0` scheme). Sent as
  `Authorization: Bearer <token>`.
- `ADAPTYV_BASE_URL` — defaults to the local mock server
  (`http://localhost:8000`). Point it at `https://devs.adaptyvbio.com/` to run
  against production. **No code branches on mock-vs-real** — only these two env
  vars change.

## Pagination envelope

Every list endpoint (`/experiments`, `/results`, `/experiments/{id}/results`,
`/sequences`, `/targets`) returns `{items, total, count, offset}` and accepts
`limit`, `offset`, `filter` (s-expression), `search`, and `sort` query params.

## Result shape

`GET /experiments/{id}/results` returns result records, each with a `summary`
array of `ResultSummary` objects. `ResultSummary` is a `oneOf` discriminated by
`result_type`:

- `result_type: "affinity"` → `AffinityResult` (binding kinetics: `binding`,
  `binding_strength`, `kd_app`, `kd_mean`, `kd_log_std`, `performance`, `replicates`, …).
- `result_type: "thermostability"` → `ThermostabilityResult` (`tm`,
  `onset_pts_for_ratio`, `inflection_pts_for_ratio`, …).

Use `analysis.flatten_result_summaries()` to unwrap the `summary` arrays into a
flat list before analysis.

See `references/api-field-glossary.md` for the fields the review rules consume.
