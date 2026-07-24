"""Deterministic, LLM-free assertions over analysis.py's anomaly rules.

Each fixture under evals/fixtures/ isolates one rule (or, for case_01, asserts
that a clean strong binder produces zero false positives). These always run in
CI — no network, no LLM.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from adaptyv_review_agent.analysis import analyze_results

FIXTURES_DIR = Path(__file__).parent / "fixtures"

CASES = {
    "case_01_clean_affinity": set(),
    "case_02_weak_binding": {"weak_or_no_binding"},
    "case_03_no_binding": {"weak_or_no_binding", "no_binding", "low_expression"},
    "case_04_poor_fit_quality": {"poor_fit_quality"},
    "case_05_wide_kd_ci": {"wide_kd_confidence_interval"},
    "case_06_worse_than_control": {"worse_than_control"},
    "case_07_low_tm": {"low_tm"},
    "case_08_borderline_tm": {"borderline_tm"},
    "case_09_multiple_transitions": {"multiple_unfolding_transitions"},
}


@pytest.mark.parametrize("case_name,expected_rules", CASES.items())
def test_case_fires_expected_rules(case_name: str, expected_rules: set[str]) -> None:
    results = json.loads((FIXTURES_DIR / f"{case_name}.json").read_text(encoding="utf-8"))
    findings = analyze_results(results)
    assert {f.rule for f in findings} == expected_rules


def test_clean_case_has_no_findings() -> None:
    results = json.loads((FIXTURES_DIR / "case_01_clean_affinity.json").read_text(encoding="utf-8"))
    assert analyze_results(results) == []
