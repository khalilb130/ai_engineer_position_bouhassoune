from __future__ import annotations

import uuid

from fastapi import Header, HTTPException


def require_bearer_token(authorization: str | None = Header(default=None)) -> str:
    """Mirrors the real API's ``Adaptyv Biscuits v0`` bearer scheme.

    The mock accepts any non-empty token (it isn't validating real credentials),
    but rejects missing/malformed headers with the real ``ErrorResponse`` shape.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail={"error": "missing or malformed Authorization header", "request_id": str(uuid.uuid4())},
        )
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=401,
            detail={"error": "empty bearer token", "request_id": str(uuid.uuid4())},
        )
    return token
