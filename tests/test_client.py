from __future__ import annotations

import pytest
from httpx import HTTPStatusError

from adaptyv_review_agent.client import AdaptyvClient


def test_list_experiments_returns_pagination_envelope(adaptyv_client: AdaptyvClient) -> None:
    page = adaptyv_client.list_experiments()
    assert set(page.keys()) == {"items", "total", "count", "offset"}
    assert page["total"] == 2


def test_get_experiment_by_id(adaptyv_client: AdaptyvClient) -> None:
    experiment = adaptyv_client.get_experiment("d1723842-4efe-4330-906c-94fa2500f9aa")
    assert experiment["code"] == "EXP-2026-001"
    assert experiment["experiment_spec"]["experiment_type"] == "affinity"


def test_get_experiment_results(adaptyv_client: AdaptyvClient) -> None:
    from adaptyv_review_agent.analysis import flatten_result_summaries

    page = adaptyv_client.get_experiment_results("d1723842-4efe-4330-906c-94fa2500f9aa")
    assert page["items"][0]["result_type"] == "affinity"
    summaries = flatten_result_summaries(page["items"])
    assert len(summaries) == 5
    assert all(s["result_type"] == "affinity" for s in summaries)


def test_unknown_experiment_returns_404(adaptyv_client: AdaptyvClient) -> None:
    with pytest.raises(HTTPStatusError) as exc_info:
        adaptyv_client.get_experiment("00000000-0000-0000-0000-000000000000")
    assert exc_info.value.response.status_code == 404
