# Architecture

## Why this project

Adaptyv's AI Engineer role is internal-facing: wrap internal APIs into installable
SDKs/MCP servers, turn manual processes into agents, pull data into insights, and
set up evals + observability so systems catch regressions automatically. This
project is a narrow, high-polish instance of exactly that: an agent that reviews
Foundry experiment results, built against the **real** Foundry OpenAPI spec
(`schema_api`) and packaged so a teammate can adopt it with one `apm install`.

## Three-stage pipeline

```
  natural-language ask
          │
          ▼
┌───────────────────────┐   Stage 1: agentic retrieval
│ Agent + Foundry tools │   (Microsoft Agent Framework + Mistral API)
│  tools.py / agent.py  │   decides which experiment/results to fetch
└──────────┬────────────┘
           │ raw ResultSummary JSON
           ▼
┌───────────────────────┐   Stage 2: deterministic analysis
│  analysis.py (no LLM)  │   fixed, documented rules → Finding[]
│  100% unit-/eval-able  │   the LLM never decides what is an anomaly
└──────────┬────────────┘
           │ Finding[] (each with exact evidence)
           ▼
┌───────────────────────┐   Stage 3: narration
│  agent narrates + report.py │  prose summary constrained to the findings;
│                        │   never invents numbers not in the evidence
└───────────────────────┘
```

The split is deliberate: **anomaly detection is deterministic**, so the evals in
`evals/test_analysis_heuristics.py` assert exact rule firing with zero LLM
flakiness. That's what makes "evals catch regressions automatically" concrete.

## Components

| File | Responsibility |
|------|----------------|
| `config.py` | env-driven settings (base URL, token, Mistral key/model, OTel flags) |
| `client.py` | `AdaptyvClient`: paginated httpx wrapper over the Foundry API |
| `tools.py` | `@tool`-decorated functions exposed to the Agent (1:1 with endpoints) |
| `analysis.py` | deterministic anomaly engine → `Finding[]` (pure Python) |
| `report.py` | `Finding[]` + narrative → markdown report |
| `agent.py` | builds `Agent(OpenAIChatClient(base_url=Mistral, …), tools=…)` |
| `observability.py` | Agent Framework OpenTelemetry setup + a custom analysis span |
| `cli.py` | `python -m adaptyv_review_agent review …` |

## Mock vs. real API

`client.py` has **zero** mock-vs-real branching. The local FastAPI mock
(`mock_server/`) serves a schema-faithful subset of the real endpoints; switching
to production is only `ADAPTYV_BASE_URL` + `ADAPTYV_API_TOKEN`.
`tests/test_mock_server.py` validates the mock's responses against `schema_api`
itself (via `openapi-core`), so the mock can't silently drift from the real spec.

## Packaging (apm)

The `.apm/` directory is the authoring source (instructions, skills, agent).
`apm compile` generates this repo's own `AGENTS.md`/`CLAUDE.md`. A consumer runs:

```bash
apm install khalilb130/ai_engineer_position_bouhassoune#v0.1.0
```

and APM materializes the primitives into their workspace — skills →
`.claude/skills/`, agent → `.claude/agents/`, instructions → `.claude/rules/`
(plus the Copilot/`.agents` equivalents). No registry or publish step is needed.

## Wiring the real Foundry MCP server (once sandbox credentials arrive)

`apm.yml`'s `dependencies.mcp` is intentionally empty for v0.1.0 so `apm install`
never blocks a reviewer without credentials. Once a sandbox token is issued,
declare the Foundry MCP server there:

```yaml
dependencies:
  apm: []
  mcp:
    - name: adaptyv-foundry
      url: https://mcp.testing.adaptyvbio.com   # sandbox; prod: mcp.adaptyvbio.com
      headers:
        Authorization: "Bearer ${ADAPTYV_API_TOKEN}"
```

Then re-verify the review flow against `mcp.testing.adaptyvbio.com` instead of the
local mock.
