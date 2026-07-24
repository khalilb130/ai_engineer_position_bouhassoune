from __future__ import annotations

from adaptyv_review_agent import tools


def test_all_tools_exposed() -> None:
    names = {getattr(t, "name", getattr(t, "__name__", None)) for t in tools.ALL_TOOLS}
    assert "list_experiments" in names
    assert "get_experiment_results" in names
    assert len(tools.ALL_TOOLS) == 5
