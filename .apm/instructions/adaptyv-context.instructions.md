---
description: Always-on context for working with Adaptyv Foundry experiment data.
applyTo: "src/**,evals/**,mock_server/**"
---

# Adaptyv Foundry context

This project reviews **Adaptyv Foundry** experiment results and flags anomalies.

- The Foundry API base URL is `https://devs.adaptyvbio.com/`; auth is a bearer
  token (`Adaptyv Biscuits v0` scheme) supplied via `ADAPTYV_API_TOKEN`. During
  development it points at the local mock server via `ADAPTYV_BASE_URL`.
- All list endpoints return the same envelope: `{items, total, count, offset}`.
- A result record wraps a `summary` array of `ResultSummary` objects, each tagged
  by `result_type` (`affinity` or `thermostability`).

**Non-negotiable rule:** never invent Kd, koff, kon, or Tm values, sequence names,
or experiment ids. Every number in a report must come from the fetched JSON or the
structured `Finding` evidence. The LLM narrates findings; the deterministic
`analysis.py` engine decides what counts as an anomaly.
