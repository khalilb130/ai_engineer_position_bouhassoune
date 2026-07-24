from __future__ import annotations

import json
from typing import Annotated

from agent_framework import tool
from pydantic import Field

from .client import AdaptyvClient
from .config import get_settings


def _client() -> AdaptyvClient:
    return AdaptyvClient(get_settings())


@tool(approval_mode="never_require")
def list_experiments(
    search: Annotated[str | None, Field(description="Free-text search over experiment code/name.")] = None,
    filter: Annotated[str | None, Field(description="S-expression filter, e.g. (= status \"in_review\").")] = None,
    limit: Annotated[int, Field(description="Max experiments to return.")] = 20,
) -> str:
    """List experiments from the Adaptyv Foundry API."""
    with _client() as client:
        return json.dumps(client.list_experiments(search=search, filter=filter, limit=limit))


@tool(approval_mode="never_require")
def get_experiment(
    experiment_id: Annotated[str, Field(description="UUID of the experiment.")],
) -> str:
    """Fetch a single experiment's details by id."""
    with _client() as client:
        return json.dumps(client.get_experiment(experiment_id))


@tool(approval_mode="never_require")
def get_experiment_results(
    experiment_id: Annotated[str, Field(description="UUID of the experiment.")],
    limit: Annotated[int, Field(description="Max results to return.")] = 50,
) -> str:
    """Fetch all result readouts (affinity or thermostability) for an experiment."""
    with _client() as client:
        return json.dumps(client.get_experiment_results(experiment_id, limit=limit))


@tool(approval_mode="never_require")
def list_results(
    search: Annotated[str | None, Field(description="Free-text search over results.")] = None,
    filter: Annotated[str | None, Field(description="S-expression filter over result fields.")] = None,
    limit: Annotated[int, Field(description="Max results to return.")] = 50,
) -> str:
    """List result readouts across experiments."""
    with _client() as client:
        return json.dumps(client.list_results(search=search, filter=filter, limit=limit))


@tool(approval_mode="never_require")
def get_target(
    target_id: Annotated[str, Field(description="UUID of the target catalog entry.")],
) -> str:
    """Fetch full details for a catalog target."""
    with _client() as client:
        return json.dumps(client.get_target(target_id))


ALL_TOOLS = [list_experiments, get_experiment, get_experiment_results, list_results, get_target]
