from __future__ import annotations

from agent_framework import Agent
from agent_framework.openai import OpenAIChatCompletionClient

from .config import Settings
from .tools import ALL_TOOLS

INSTRUCTIONS = """\
You are the Adaptyv Experiment Reviewer. You help scientists find experiments and \
results in the Foundry API using your tools, then hand the raw JSON off for \
deterministic anomaly analysis.

Rules:
- Only call tools to retrieve data; never fabricate experiment ids, sequence names, \
  Kd/Tm values, or any other numbers.
- When narrating findings, only restate what is present in the structured \
  Finding evidence you are given — do not compute or guess new numbers.
- Keep responses concise and focused on what a bench scientist needs to act on.
"""


def build_agent(settings: Settings) -> Agent:
    # OpenAIChatCompletionClient (not OpenAIChatClient) — the latter uses OpenAI's
    # Responses API, which Mistral's endpoint doesn't implement (404). This one
    # talks /v1/chat/completions, which Mistral is compatible with.
    client = OpenAIChatCompletionClient(
        base_url=settings.mistral_base_url,
        api_key=settings.mistral_api_key,
        model=settings.mistral_model,
    )
    return Agent(
        client=client,
        name="ExperimentReviewer",
        instructions=INSTRUCTIONS,
        tools=ALL_TOOLS,
    )
