"""AC-INFRA-005. Схема project_map и вектор фразы checkout длины 1024."""

from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator

from embedding import deterministic_embedding
from mock_client import content_json, make_client, post_chat

ROOT = Path(__file__).resolve().parents[3]


def test_ac_infra_005_project_map_and_embedding() -> None:
    client = make_client()
    chat = post_chat(client, "project_map")
    assert chat.status_code == 200
    parsed = content_json(chat)
    schema = json.loads(
        (ROOT / "docs" / "contracts" / "llm" / "project_map.schema.json").read_text(
            encoding="utf-8"
        )
    )
    Draft202012Validator(schema).validate(parsed)

    embedding = client.post(
        "/v1/embeddings",
        json={"model": "timeweb/bge-m3", "input": "checkout"},
    )
    assert embedding.status_code == 200
    vector = embedding.json()["data"][0]["embedding"]
    assert len(vector) == 1024
    assert vector == deterministic_embedding("checkout")
