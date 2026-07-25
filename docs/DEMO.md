# Demo protocol

A reproducible walkthrough of the project. Anyone can follow these steps to see
the agent work end-to-end; it doubles as the shot list for the recorded demo.

Each step maps to a claim: **reliable**, **real**, **adoptable**.

## Prerequisites

```bash
uv sync --extra dev              # install from the lockfile
cp .env.example .env             # then set MISTRAL_API_KEY (free key, console.mistral.ai)
```

`MISTRAL_API_KEY` is only needed for the narration step (3); everything else runs
without a key. Use a real terminal (PowerShell / IDE terminal) rather than Git Bash.

## Step 1 — Reliable: deterministic tests + evals

```bash
uv run pytest -q
uv run python -m evals.run_evals
```

**Shows:** 17 tests pass with no network or LLM. Nine eval fixtures each isolate one
anomaly rule (plus a clean case that asserts no over-flagging), and a contract test
validates the mock's responses against the real `schema_api`. This is what makes
"evals catch regressions automatically" concrete.

Expected: `17 passed` and a table where every case is `PASS`.

## Step 2 — Real: live review against the Foundry-shaped API

Terminal A (leave running):

```bash
uv run uvicorn mock_server.app:app --port 8000
```

Terminal B:

```bash
uv run python -m adaptyv_review_agent review --experiment-id d1723842-4efe-4330-906c-94fa2500f9aa
```

Then open `reports/d1723842-4efe-4330-906c-94fa2500f9aa.md`.

**Shows:** the pipeline fetches affinity results, runs the deterministic analysis
(three critical findings, each with the exact evidence field it fired on), and — with
a Mistral key set — adds a prose **Narrative** constrained to those numbers. Console
also prints the OpenTelemetry span `analyze_results` with `adaptyv.flags_found`.
Switching to the real API is just `ADAPTYV_BASE_URL` + `ADAPTYV_API_TOKEN` — no code change.

Optional: repeat with the thermostability experiment `71a095e2-befb-4df9-86c3-baa5bb3d36e0`.

## Step 3 — Adoptable: one-command install

From an empty directory:

```bash
cd ~/demo-adaptyv && git init
apm install khalilb130/ai_engineer_position_bouhassoune#v0.1.0
ls .claude/skills .claude/agents
```

**Shows:** from an empty folder, one command pulls the `experiment-result-review` and
`adaptyv-api-access` skills plus the `experiment-reviewer` agent straight into a Claude
Code / Copilot workspace — no registry, no publish step. This is the difference between
"an agent that runs on my machine" and "a capability a teammate adopts in one command".

## Timing (for the recording)

| Segment | Target | Focus |
|---------|--------|-------|
| Intro | 0:30 | reliable / real / adoptable |
| Architecture | 0:45 | the sequence diagram in `ARCHITECTURE.md` |
| Step 1 | 1:00 | evals green |
| Step 2 | 1:00 | live report + narrative |
| Step 3 | 1:00 | `apm install` from an empty folder |
| Wrap | 0:30 | observability, real-API swap, MCP ready |
