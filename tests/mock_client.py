"""Клиент llm-mock для критериев AC-INFRA."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from app import create_app
from config import Config

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "mocks" / "llm-mock" / "fixtures"


def make_client() -> TestClient:
    cfg = Config(
        host="127.0.0.1",
        port=8090,
        fixtures=FIXTURES,
        embedding_dim=1024,
        log_level="error",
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
) -> Any:
    headers: dict[str, str] = {}
    if key is not None:
        headers["X-Daas-Fixture-Key"] = key
    if role is not None:
        headers["X-Daas-Model-Role"] = role
    if error is not None:
        headers["X-Daas-Mock-Error"] = error
    return client.post("/v1/chat/completions", json=chat_body(schema), headers=headers)


def content_json(response: Any) -> Any:
    return json.loads(response.json()["choices"][0]["message"]["content"])
