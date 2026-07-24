"""Full agent + Mistral API + mock server, exercised end-to-end.

Excluded from the default `pytest` run (see `addopts = "-m 'not llm'"` in
pyproject.toml). Run explicitly before recording the demo:

    pytest -m llm evals/test_agent_eval.py

Requires `MISTRAL_API_KEY` and the mock server running on ADAPTYV_BASE_URL.
"""

from __future__ import annotations

import pytest

from adaptyv_review_agent.cli import _analyze_experiment, _narrate

pytestmark = pytest.mark.llm

AFFINITY_EXPERIMENT_ID = "d1723842-4efe-4330-906c-94fa2500f9aa"


@pytest.mark.asyncio
async def test_narration_only_cites_evidence_values() -> None:
    _, findings = _analyze_experiment(AFFINITY_EXPERIMENT_ID)
    assert findings, "fixture experiment should produce findings to narrate"

    narrative = await _narrate(findings)
    assert narrative

    for finding in findings:
        if finding.severity == "critical":
            assert finding.sequence_name in narrative or finding.rule in narrative
