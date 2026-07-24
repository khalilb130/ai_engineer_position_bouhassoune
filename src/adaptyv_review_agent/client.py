from __future__ import annotations

from typing import Any

import httpx

from .config import Settings


class AdaptyvClient:
    """Thin wrapper over the Adaptyv Foundry API.

    Points at the local mock server by default; swapping ``ADAPTYV_BASE_URL`` /
    ``ADAPTYV_API_TOKEN`` to real Foundry credentials is the only change needed
    to run against production — no code branches on mock-vs-real.
    """

    def __init__(self, settings: Settings, *, http_client: httpx.Client | None = None) -> None:
        # ``http_client`` lets tests inject a Starlette TestClient (a sync httpx
        # client wired to the ASGI mock app); production builds a plain client.
        self._client = http_client or httpx.Client(
            base_url=settings.adaptyv_base_url,
            headers={"Authorization": f"Bearer {settings.adaptyv_api_token}"},
            timeout=30.0,
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "AdaptyvClient":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        response = self._client.get(path, params={k: v for k, v in (params or {}).items() if v is not None})
        response.raise_for_status()
        return response.json()

    def _list(
        self,
        path: str,
        *,
        limit: int = 50,
        offset: int = 0,
        filter: str | None = None,
        search: str | None = None,
        sort: str | None = None,
    ) -> dict[str, Any]:
        return self._get(
            path,
            {"limit": limit, "offset": offset, "filter": filter, "search": search, "sort": sort},
        )

    def list_experiments(
        self, *, limit: int = 50, offset: int = 0, filter: str | None = None, search: str | None = None
    ) -> dict[str, Any]:
        return self._list("/api/v1/experiments", limit=limit, offset=offset, filter=filter, search=search)

    def get_experiment(self, experiment_id: str) -> dict[str, Any]:
        return self._get(f"/api/v1/experiments/{experiment_id}")

    def get_experiment_results(
        self, experiment_id: str, *, limit: int = 50, offset: int = 0
    ) -> dict[str, Any]:
        return self._list(f"/api/v1/experiments/{experiment_id}/results", limit=limit, offset=offset)

    def get_experiment_sequences(self, experiment_id: str, *, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        return self._list(f"/api/v1/experiments/{experiment_id}/sequences", limit=limit, offset=offset)

    def list_results(
        self, *, limit: int = 50, offset: int = 0, filter: str | None = None, search: str | None = None
    ) -> dict[str, Any]:
        return self._list("/api/v1/results", limit=limit, offset=offset, filter=filter, search=search)

    def get_result(self, result_id: str) -> dict[str, Any]:
        return self._get(f"/api/v1/results/{result_id}")

    def list_sequences(self, *, limit: int = 50, offset: int = 0) -> dict[str, Any]:
        return self._list("/api/v1/sequences", limit=limit, offset=offset)

    def get_target(self, target_id: str) -> dict[str, Any]:
        return self._get(f"/api/v1/targets/{target_id}")

    def whoami(self) -> dict[str, Any]:
        return self._get("/api/v1/whoami")
