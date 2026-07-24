from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path

import typer
from rich.console import Console

from .analysis import analyze_results, flatten_result_summaries
from .client import AdaptyvClient
from .config import get_settings
from .observability import review_span, setup_observability
from .report import render_report

app = typer.Typer(add_completion=False, no_args_is_help=True)
console = Console()


@app.callback()
def _main() -> None:
    """Adaptyv Experiment Review Agent."""

_UUID_RE = re.compile(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}")


def _analyze_experiment(experiment_id: str) -> tuple[list[dict], list]:
    """Stage 1+2: fetch an experiment's results and run deterministic analysis."""
    settings = get_settings()
    with AdaptyvClient(settings) as client:
        page = client.get_experiment_results(experiment_id)
    results = flatten_result_summaries(page.get("items", []))
    with review_span(experiment_id) as span:
        findings = analyze_results(results)
        if span is not None:
            span.set_attribute("adaptyv.flags_found", len(findings))
    return results, findings


async def _narrate(findings: list, query: str | None = None) -> str | None:
    """Stage 3: LLM narration, constrained to the given Finding evidence only."""
    settings = get_settings()
    if not settings.mistral_api_key:
        return None

    from .agent import build_agent

    agent = build_agent(settings)
    findings_json = json.dumps([f.__dict__ for f in findings], default=str)
    prompt = (
        f"Here are the structured findings from a deterministic review "
        f"({'in response to: ' + query if query else 'no free-text query'}):\n\n"
        f"{findings_json}\n\n"
        "Write a 2-4 sentence prose summary for a bench scientist. Only reference "
        "values present above — never invent or compute new numbers."
    )
    result = await agent.run(prompt)
    return str(result)


async def _resolve_experiment_id(query: str) -> str:
    """Stage 1: let the agent pick the relevant experiment via its tools."""
    settings = get_settings()
    from .agent import build_agent

    agent = build_agent(settings)
    result = await agent.run(
        f"Given this request: '{query}', use your tools to find the single most "
        "relevant experiment and reply with ONLY its UUID, nothing else."
    )
    match = _UUID_RE.search(str(result))
    if not match:
        raise typer.BadParameter(f"Agent could not resolve an experiment id from: {result!r}")
    return match.group(0)


@app.command()
def review(
    experiment_id: str = typer.Option(None, "--experiment-id", help="Review a specific experiment (deterministic, no LLM retrieval)."),
    query: str = typer.Option(None, "--query", help="Free-text request; the agent finds the relevant experiment."),
    output: Path = typer.Option(Path("reports"), "--output", help="Directory to write the markdown report into."),
) -> None:
    """Review an experiment's results and write a markdown report."""
    settings = get_settings()
    setup_observability(settings)

    if not experiment_id and not query:
        raise typer.BadParameter("Provide either --experiment-id or --query.")

    if query and not experiment_id:
        experiment_id = asyncio.run(_resolve_experiment_id(query))
        console.print(f"[dim]Resolved experiment id: {experiment_id}[/dim]")

    _, findings = _analyze_experiment(experiment_id)
    narrative = asyncio.run(_narrate(findings, query)) if (query or get_settings().mistral_api_key) else None

    report_md = render_report(findings, title=f"Experiment {experiment_id} Review", narrative=narrative)

    output.mkdir(parents=True, exist_ok=True)
    report_path = output / f"{experiment_id}.md"
    report_path.write_text(report_md, encoding="utf-8")

    console.print(report_md)
    console.print(f"[green]Report written to {report_path}[/green]")


if __name__ == "__main__":
    app()
