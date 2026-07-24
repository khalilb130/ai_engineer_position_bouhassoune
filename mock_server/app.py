from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from .auth import require_bearer_token

FIXTURES_DIR = Path(__file__).parent / "fixtures"

app = FastAPI(title="Adaptyv Foundry API (mock)")


def _load(name: str) -> Any:
    return json.loads((FIXTURES_DIR / f"{name}.json").read_text(encoding="utf-8"))


EXPERIMENTS = {e["id"]: e for e in _load("experiments")}
RESULTS_BY_EXPERIMENT = _load("results")
TARGETS = _load("targets")
SEQUENCES = _load("sequences")


@app.exception_handler(HTTPException)
async def error_response_handler(request: Request, exc: HTTPException) -> JSONResponse:
    detail = exc.detail if isinstance(exc.detail, dict) else {"error": str(exc.detail), "request_id": str(uuid.uuid4())}
    return JSONResponse(status_code=exc.status_code, content=detail, headers={"x-request-id": detail["request_id"]})


def _paginate(items: list[Any], limit: int = 50, offset: int = 0) -> dict[str, Any]:
    page = items[offset : offset + limit]
    return {"items": page, "total": len(items), "count": len(page), "offset": offset}


@app.get("/api/v1/whoami")
def whoami(_: str = Depends(require_bearer_token)) -> dict[str, Any]:
    return {
        "organizations": ["mock-org"],
        "permissions": ["read", "write"],
        "active_organization_id": "mock-org",
        "token_expires_at": None,
        "user_id": "mock-user",
    }


@app.get("/api/v1/experiments")
def list_experiments(
    limit: int = 50,
    offset: int = 0,
    filter: str | None = None,
    search: str | None = None,
    sort: str | None = None,
    _: str = Depends(require_bearer_token),
) -> dict[str, Any]:
    items = [
        {k: v for k, v in e.items() if k != "experiment_spec"} for e in EXPERIMENTS.values()
    ]
    if search:
        items = [e for e in items if search.lower() in json.dumps(e).lower()]
    return _paginate(items, limit, offset)


@app.get("/api/v1/experiments/{experiment_id}")
def get_experiment(experiment_id: str, _: str = Depends(require_bearer_token)) -> dict[str, Any]:
    experiment = EXPERIMENTS.get(experiment_id)
    if experiment is None:
        raise HTTPException(status_code=404, detail={"error": "experiment not found", "request_id": str(uuid.uuid4())})
    return experiment


@app.get("/api/v1/experiments/{experiment_id}/results")
def get_experiment_results(
    experiment_id: str, limit: int = 50, offset: int = 0, _: str = Depends(require_bearer_token)
) -> dict[str, Any]:
    if experiment_id not in EXPERIMENTS:
        raise HTTPException(status_code=404, detail={"error": "experiment not found", "request_id": str(uuid.uuid4())})
    return _paginate(RESULTS_BY_EXPERIMENT.get(experiment_id, []), limit, offset)


@app.get("/api/v1/experiments/{experiment_id}/sequences")
def get_experiment_sequences(
    experiment_id: str, limit: int = 50, offset: int = 0, _: str = Depends(require_bearer_token)
) -> dict[str, Any]:
    items = [s for s in SEQUENCES if s["experiment_id"] == experiment_id]
    return _paginate(items, limit, offset)


@app.get("/api/v1/results")
def list_results(
    limit: int = 50,
    offset: int = 0,
    filter: str | None = None,
    search: str | None = None,
    sort: str | None = None,
    _: str = Depends(require_bearer_token),
) -> dict[str, Any]:
    all_results = [r for results in RESULTS_BY_EXPERIMENT.values() for r in results]
    return _paginate(all_results, limit, offset)


@app.get("/api/v1/sequences")
def list_sequences(limit: int = 50, offset: int = 0, _: str = Depends(require_bearer_token)) -> dict[str, Any]:
    return _paginate(SEQUENCES, limit, offset)


@app.get("/api/v1/targets/{target_id}")
def get_target(target_id: str, _: str = Depends(require_bearer_token)) -> dict[str, Any]:
    target = TARGETS.get(target_id)
    if target is None:
        raise HTTPException(status_code=404, detail={"error": "target not found", "request_id": str(uuid.uuid4())})
    return target
