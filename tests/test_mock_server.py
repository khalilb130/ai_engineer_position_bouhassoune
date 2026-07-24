"""Contract test: mock responses must validate against the real schema_api.

Uses openapi-core to check that every fixture-backed endpoint the agent calls
returns a body conforming to the real OpenAPI spec, so the mock can't silently
drift from production.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from openapi_core import OpenAPI
from openapi_core.contrib.requests import RequestsOpenAPIRequest, RequestsOpenAPIResponse

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schema_api"


@pytest.fixture(scope="module")
def openapi() -> OpenAPI:
    spec = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return OpenAPI.from_dict(spec)


PROD_BASE = "https://devs.adaptyvbio.com"


def _validate(openapi: OpenAPI, client, method: str, path: str) -> None:
    import requests

    # The request object only identifies which operation to validate against;
    # it's built with the real production base URL (the schema's declared server)
    # while the response body comes from the mock client.
    request = requests.Request(method=method, url=f"{PROD_BASE}{path}", headers={"Authorization": "Bearer mock"})
    prepared = request.prepare()
    raw = client.request(method, path)
    response = requests.Response()
    response.status_code = raw.status_code
    response._content = raw.content
    response.headers["Content-Type"] = "application/json"
    openapi.validate_response(
        RequestsOpenAPIRequest(prepared),
        RequestsOpenAPIResponse(response),
    )


def test_experiments_list_conforms(openapi: OpenAPI, adaptyv_client) -> None:
    _validate(openapi, adaptyv_client._client, "GET", "/api/v1/experiments")


def test_experiment_results_conform(openapi: OpenAPI, adaptyv_client) -> None:
    _validate(
        openapi,
        adaptyv_client._client,
        "GET",
        "/api/v1/experiments/d1723842-4efe-4330-906c-94fa2500f9aa/results",
    )
