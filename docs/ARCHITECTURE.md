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

## Sequence diagram

End-to-end flow of `python -m adaptyv_review_agent review`. Stage 1 (dashed box)
only runs in `--query` mode; `--experiment-id` skips straight to stage 2.

```mermaid
sequenceDiagram
    actor User
    participant CLI as cli.py
    participant Agent as agent.py<br/>(Agent Framework)
    participant Mistral as Mistral API
    participant Tools as tools.py
    participant Client as client.py<br/>(AdaptyvClient)
    participant API as Foundry API<br/>(mock or real)
    participant Analysis as analysis.py<br/>(deterministic)
    participant Report as report.py

    User->>CLI: review --query "..."  (or --experiment-id)
    CLI->>CLI: setup_observability()

    rect rgb(238, 244, 255)
    note over CLI,API: Stage 1 — agentic retrieval (only in --query mode)
    CLI->>Agent: _resolve_experiment_id(query)
    Agent->>Mistral: run(prompt, tools=[...])
    Mistral-->>Agent: tool call: list_experiments / get_experiment_results
    Agent->>Tools: invoke tool
    Tools->>Client: list_experiments(...)
    Client->>API: GET /api/v1/experiments (Bearer token)
    API-->>Client: {items, total, count, offset}
    Client-->>Tools: JSON
    Tools-->>Agent: JSON
    Agent->>Mistral: continue with tool result
    Mistral-->>Agent: experiment UUID
    Agent-->>CLI: experiment_id
    end

    note over CLI,Analysis: Stage 2 — deterministic analysis (zero LLM)
    CLI->>Client: get_experiment_results(experiment_id)
    Client->>API: GET /api/v1/experiments/{id}/results
    API-->>Client: result records ({summary: [ResultSummary]})
    Client-->>CLI: page
    CLI->>Analysis: flatten_result_summaries() then analyze_results()
    Analysis-->>CLI: Finding[] (each with exact evidence)

    opt Stage 3 — narration (only if MISTRAL_API_KEY set)
    CLI->>Agent: _narrate(findings)
    Agent->>Mistral: run("summarize these findings, invent no numbers")
    Mistral-->>Agent: prose summary
    Agent-->>CLI: narrative
    end

    CLI->>Report: render_report(findings, narrative)
    Report-->>CLI: markdown
    CLI->>User: reports/<experiment-id>.md + console output
```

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
