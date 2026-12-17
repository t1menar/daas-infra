"""Конверты HTTP: chat completion, embeddings и ошибки мока."""

from __future__ import annotations

from typing import Any

HTTP_ERRORS: dict[str, tuple[int, str]] = {
    "401": (401, "Ошибка авторизации мока"),
    "403": (403, "Доступ запрещен моком"),
    "429": (429, "Слишком много запросов"),
    "500": (500, "Ошибка мока"),
    "timeout": (504, "Таймаут мока"),
}

SCHEMA_FAIL_BODY: dict[str, Any] = {"schema_fail": True}
INVALID_JSON_CONTENT = "not-json"


def error_body(code: str, message: str, details: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details or {}}}


def validation_error(field: str, message: str) -> dict[str, Any]:
    return error_body("VALIDATION_ERROR", message, {"field": field})


def chat_completion(completion_id: str, content: str) -> dict[str, Any]:
    return {
        "id": completion_id,
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }
        ],
    }


def embedding_response(model: str, vectors: list[list[float]]) -> dict[str, Any]:
    return {
        "object": "list",
        "model": model,
        "data": [
            {"object": "embedding", "index": index, "embedding": vector}
            for index, vector in enumerate(vectors)
        ],
    }
