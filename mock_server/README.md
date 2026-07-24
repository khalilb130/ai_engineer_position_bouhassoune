# Mock Foundry server

A schema-faithful subset of the real Adaptyv Foundry API (`experiments`, `results`,
`sequences`, `targets`, `whoami`), served from the static fixtures in `fixtures/`.

`src/adaptyv_review_agent/client.py` has zero mock-vs-real branching — only
`ADAPTYV_BASE_URL` / `ADAPTYV_API_TOKEN` differ between this mock and the real API.

Run it:

```bash
uvicorn mock_server.app:app --port 8000
```

Any non-empty bearer token is accepted; missing/empty tokens return a 401 shaped
like the real API's `ErrorResponse` (`{"error": ..., "request_id": ...}`), with
`x-request-id` echoed as a header.

`tests/test_mock_server.py` validates these fixture-backed responses against
`schema_api` itself (via `openapi-core`), so the mock can't silently drift from
the real spec.
