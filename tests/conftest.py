from __future__ import annotations

import pytest
from starlette.testclient import TestClient

from adaptyv_review_agent.client import AdaptyvClient
from adaptyv_review_agent.config import Settings
from mock_server.app import app as mock_app


@pytest.fixture
def test_client() -> TestClient:
    return TestClient(mock_app, base_url="http://testserver", headers={"Authorization": "Bearer mock-token"})


@pytest.fixture
def adaptyv_client(test_client: TestClient) -> AdaptyvClient:
    settings = Settings(adaptyv_base_url="http://testserver", adaptyv_api_token="mock-token")
    client = AdaptyvClient(settings, http_client=test_client)
    yield client
    client.close()
