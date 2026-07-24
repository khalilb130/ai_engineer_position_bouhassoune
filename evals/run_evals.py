"""Pass/fail summary table for the deterministic eval fixtures — handy for the demo recording."""

from __future__ import annotations

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from adaptyv_review_agent.analysis import analyze_results
from evals.test_analysis_heuristics import CASES, FIXTURES_DIR


def main() -> None:
    console = Console()
    table = Table(title="Deterministic anomaly-heuristic evals")
    table.add_column("Case")
    table.add_column("Expected rules")
    table.add_column("Actual rules")
    table.add_column("Result")

    all_passed = True
    for case_name, expected_rules in CASES.items():
        results = json.loads((FIXTURES_DIR / f"{case_name}.json").read_text(encoding="utf-8"))
        actual_rules = {f.rule for f in analyze_results(results)}
        passed = actual_rules == expected_rules
        all_passed &= passed
        table.add_row(
            case_name,
            ", ".join(sorted(expected_rules)) or "(none)",
            ", ".join(sorted(actual_rules)) or "(none)",
            "[green]PASS[/green]" if passed else "[red]FAIL[/red]",
        )

    console.print(table)
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
