"""Общие вызовы HTTP для тестов мока."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from app import create_app
from config import Config

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def make_client(fixtures: Path | None = None, level: str = "error") -> TestClient:
    cfg = Config(
        host="127.0.0.1",
        port=8090,
        fixtures=fixtures or FIXTURES,
        embedding_dim=1024,
        log_level=level,
    )
    return TestClient(create_app(cfg))


def chat_body(schema: str) -> dict[str, Any]:
    return {
        "model": "anthropic/claude-sonnet-5",
        "messages": [{"role": "user", "content": "ping"}],
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": schema, "strict": True, "schema": {}},
        },
    }


def post_chat(
    client: TestClient,
    schema: str,
    *,
    key: str | None = None,
    role: str | None = None,
    error: str | None = None,
    trace: str | None = None,
    content: str = "ping",
    extra_headers: dict[str, str] | None = None,
) -> Any:
    headers: dict[str, str] = {}
    if key is not None:
        headers["X-Daas-Fixture-Key"] = key
    if role is not None:
        headers["X-Daas-Model-Role"] = role
    if error is not None:
        headers["X-Daas-Mock-Error"] = error
    if trace is not None:
        headers["X-Trace-Id"] = trace
    if extra_headers:
        headers.update(extra_headers)
    body = chat_body(schema)
    body["messages"] = [{"role": "user", "content": content}]
    return client.post("/v1/chat/completions", json=body, headers=headers)


def content_json(response: Any) -> Any:
    return json.loads(response.json()["choices"][0]["message"]["content"])
