# Adaptyv Experiment Review Agent

An agent that reviews **Adaptyv Foundry** experiment results (affinity +
thermostability), flags anomalies against documented heuristics, and produces a
markdown review report — built against Adaptyv's real Foundry OpenAPI spec and
packaged so a teammate can adopt it with a single `apm install`.

Built by Khalil Bouhassoune as a take-home for the Adaptyv Bio **AI Engineer** role.

## What it does

Given a natural-language ask (or a specific experiment id), the agent:

1. **retrieves** the relevant experiment/results via the Foundry API
   (Microsoft Agent Framework, tools mapped 1:1 to real endpoints),
2. runs a **deterministic** anomaly-detection engine over the results
   (pure Python, zero LLM calls — this is what the evals pin down), and
3. **narrates** the structured findings into a short report, constrained to never
   invent numbers not present in the evidence.

See [`docs/DEMO.md`](docs/DEMO.md) for a reproducible end-to-end walkthrough,
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for the three-stage design and
[`.apm/skills/experiment-result-review/references/anomaly-heuristics.md`](.apm/skills/experiment-result-review/references/anomaly-heuristics.md)
for the exact rules.

## Quick start

Dependencies are managed with [uv](https://docs.astral.sh/uv/) and pinned in `uv.lock`.

```bash
uv sync --extra dev          # create .venv from the lockfile (reproducible)
cp .env.example .env         # set MISTRAL_API_KEY (free key from console.mistral.ai)

# 1) start the schema-faithful mock Foundry server
uv run uvicorn mock_server.app:app --port 8000

# 2) review an experiment (deterministic; no LLM needed)
uv run python -m adaptyv_review_agent review --experiment-id d1723842-4efe-4330-906c-94fa2500f9aa

# or a free-text ask (agent picks the experiment, then narrates via Mistral):
uv run python -m adaptyv_review_agent review --query "review this week's affinity experiments"
```

(Plain `pip install -e ".[dev]"` also works if you prefer not to use uv.)

Reports land in `reports/<experiment-id>.md`. Point `ADAPTYV_BASE_URL` /
`ADAPTYV_API_TOKEN` at the real API to run against production — no code changes.

## Install as a skill/agent (for Adaptyv teammates)

Once this repo is pushed and tagged, anyone can pull the skills + agent into their
own Claude Code / Copilot workspace with the [`apm`](https://github.com/microsoft/apm)
package manager:

```bash
pip install apm-cli
apm install khalilb130/ai_engineer_position_bouhassoune#v0.1.0
```

This materializes the `experiment-result-review` and `adaptyv-api-access` skills,
the `experiment-reviewer` agent, and the Adaptyv context instruction into
`.claude/` (and the Copilot equivalents). The only manual step is setting
`MISTRAL_API_KEY` in `.env`.

## Tests & evals

```bash
uv run pytest                    # deterministic tests + heuristic evals (no network/LLM)
uv run python -m evals.run_evals # pass/fail table of the anomaly-heuristic cases
uv run pytest -m llm             # full agent + Mistral API + mock (opt-in, needs a key)
```

## LLM

The agent runs on **Mistral AI's free "La Plateforme" API** (OpenAI-compatible,
tool-calling capable) via Agent Framework's `OpenAIChatClient`. Configure with
`MISTRAL_API_KEY` and `MISTRAL_MODEL` (default `mistral-small-latest`).
