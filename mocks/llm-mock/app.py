"""HTTP-процесс llm-mock: фикстуры, режимы ошибок, эмбеддинг."""

from __future__ import annotations

import json
import re
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any, cast

import structlog
import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from catalog import Catalog, Decision
from config import Config, require_fixtures
from embedding import deterministic_embedding, texts_from_input
from logsetup import configure_logging
from mockscript import ALLOWED_ERRORS, ALLOWED_ROLES, ScriptProblem, parse_script
from responses import (
    HTTP_ERRORS,
    INVALID_JSON_CONTENT,
    SCHEMA_FAIL_BODY,
    chat_completion,
    embedding_response,
    error_body,
    validation_error,
)

_TRACE = re.compile(r"[A-Za-z0-9-]{1,80}\Z")
_NAME = re.compile(r"[A-Za-z0-9_-]+\Z")
_QUIET_LOG: dict[str, Any] = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"null": {"class": "logging.NullHandler"}},
    "loggers": {
        "uvicorn": {"handlers": ["null"], "level": "WARNING"},
        "uvicorn.error": {"handlers": ["null"], "level": "WARNING"},
        "uvicorn.access": {"handlers": ["null"], "level": "WARNING"},
    },
}


def create_app(cfg: Config) -> FastAPI:
    configure_logging(cfg.log_level)
    catalog = Catalog(cfg.fixtures)
    log = structlog.get_logger()

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        require_fixtures(cfg)
        yield

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/v1/chat/completions")
    async def chat(request: Request) -> Response:
        body = await _read_json(request)
        if body is None:
            return _validation("body", "Тело запроса не JSON")
        model_problem = _require_model(body)
        if model_problem is not None:
            return _validation("model", model_problem)
        schema_name, problem = _chat_schema(body)
        if problem is not None or schema_name is None:
            return _validation("response_format", problem or "Нет имени схемы")
        messages = body.get("messages")
        if not isinstance(messages, list) or not messages:
            return _validation("messages", "Нет поля messages")
        role, key, header_error, header_problem = _control_headers(request)
        if header_problem is not None:
            return header_problem
        decision = catalog.resolve_chat(role, schema_name, key, header_error)
        _log_result(log, request, schema_name, role, key, decision)
        return _chat_response(decision, schema_name)

    @app.post("/v1/embeddings")
    async def embeddings(request: Request) -> Response:
        body = await _read_json(request)
        if body is None:
            return _validation("body", "Тело запроса не JSON")
        model = body.get("model")
        if not isinstance(model, str) or not model:
            return _validation("model", "Нет поля model")
        texts = texts_from_input(body.get("input"))
        if texts is None:
            return _validation("input", "Нет поля input")
        _role, _key, header_error, header_problem = _control_headers(request)
        if header_problem is not None:
            return header_problem
        if header_error:
            decision = _error_decision(header_error)
            _log_result(log, request, "", "", "", decision)
            return _embedding_error(decision, model)
        vectors = [deterministic_embedding(text, cfg.embedding_dim) for text in texts]
        _log_result(log, request, "", "", "", Decision("json"))
        return JSONResponse(embedding_response(model, vectors))

    @app.get("/__mock/script")
    def get_script() -> dict[str, list[dict[str, str]]]:
        return {"items": catalog.script_items()}

    @app.post("/__mock/script")
    async def post_script(request: Request) -> Response:
        body = await _read_json(request)
        if body is None:
            return _validation("body", "Тело запроса не JSON")
        try:
            items = parse_script(body)
        except ScriptProblem as exc:
            return _validation(exc.field, exc.message)
        catalog.replace_script(items)
        stored = catalog.script_items()
        log.info("скрипт заменен", count=len(stored))
        return JSONResponse({"items": stored})

    @app.delete("/__mock/script")
    def delete_script() -> dict[str, list[dict[str, str]]]:
        catalog.clear_script()
        log.info("скрипт очищен")
        return {"items": []}

    return app


def main() -> None:
    cfg = Config.load()
    configure_logging(cfg.log_level)
    require_fixtures(cfg)
    structlog.get_logger().info("процесс запущен", port=cfg.port)
    uvicorn.run(
        create_app(cfg),
        host=cfg.host,
        port=cfg.port,
        access_log=False,
        log_config=_QUIET_LOG,
    )


async def _read_json(request: Request) -> dict[str, Any] | None:
    raw = await request.body()
    if not raw:
        return None
    try:
        data = cast(object, json.loads(raw))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    payload: dict[str, Any] = {}
    for key, value in data.items():
        if not isinstance(key, str):
            return None
        payload[key] = value
    return payload


def _chat_schema(body: dict[str, Any]) -> tuple[str | None, str | None]:
    response_format = body.get("response_format")
    if not isinstance(response_format, dict):
        return None, "Нет имени схемы"
    schema = response_format.get("json_schema")
    if not isinstance(schema, dict):
        return None, "Нет имени схемы"
    name = schema.get("name")
    if not isinstance(name, str) or not _is_name(name):
        return None, "Недопустимое имя схемы"
    return name, None


def _require_model(body: dict[str, Any]) -> str | None:
    model = body.get("model")
    if not isinstance(model, str) or not model:
        return "Нет поля model"
    return None


def _control_headers(
    request: Request,
) -> tuple[str, str, str | None, Response | None]:
    role = request.headers.get("x-daas-model-role", "").strip()
    key = request.headers.get("x-daas-fixture-key", "").strip()
    error = request.headers.get("x-daas-mock-error", "").strip()
    if role and role not in ALLOWED_ROLES:
        return "", "", None, _validation("X-Daas-Model-Role", "Недопустимая роль")
    if key and not _is_name(key):
        return "", "", None, _validation("X-Daas-Fixture-Key", "Недопустимый ключ фикстуры")
    if error and error not in ALLOWED_ERRORS:
        return "", "", None, _validation("X-Daas-Mock-Error", "Недопустимый режим ошибки")
    return role, key, error or None, None


def _is_name(value: str) -> bool:
    return _NAME.fullmatch(value) is not None


def _validation(field: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=400, content=validation_error(field, message))


def _error_decision(name: str) -> Decision:
    if name == "invalid_json":
        return Decision("invalid_json", error=name)
    if name == "schema_fail":
        return Decision("schema_fail", error=name)
    return Decision("error", error=name)


def _chat_response(decision: Decision, schema_name: str) -> Response:
    completion_id = "chatcmpl-" + uuid.uuid4().hex
    if decision.kind == "json" and decision.payload is not None:
        content = json.dumps(decision.payload, ensure_ascii=False, separators=(",", ":"))
        return JSONResponse(chat_completion(completion_id, content))
    if decision.kind == "invalid_json":
        return JSONResponse(chat_completion(completion_id, INVALID_JSON_CONTENT))
    if decision.kind == "schema_fail":
        content = json.dumps(SCHEMA_FAIL_BODY, ensure_ascii=False, separators=(",", ":"))
        return JSONResponse(chat_completion(completion_id, content))
    if decision.kind == "missing":
        return JSONResponse(
            status_code=404,
            content=error_body(
                "MOCK_FIXTURE_NOT_FOUND",
                "Фикстура не найдена",
                {"schema": schema_name},
            ),
        )
    if decision.kind == "internal":
        return JSONResponse(
            status_code=500,
            content=error_body("INTERNAL", "Внутренняя ошибка"),
        )
    spec = HTTP_ERRORS.get(decision.error or "", (500, "Ошибка мока"))
    code = decision.error or "500"
    return JSONResponse(status_code=spec[0], content=error_body(code, spec[1]))


def _embedding_error(decision: Decision, model: str) -> Response:
    if decision.kind == "invalid_json":
        return Response(
            content=INVALID_JSON_CONTENT, status_code=200, media_type="application/json"
        )
    if decision.kind == "schema_fail":
        return JSONResponse(embedding_response(model, [[0.0]]))
    spec = HTTP_ERRORS.get(decision.error or "", (500, "Ошибка мока"))
    code = decision.error or "500"
    return JSONResponse(status_code=spec[0], content=error_body(code, spec[1]))


def _log_result(
    log: Any,
    request: Request,
    schema_name: str,
    role: str,
    key: str,
    decision: Decision,
) -> None:
    outcome = "ok" if decision.kind == "json" else (decision.error or decision.kind)
    fields: dict[str, object] = {
        "schema": schema_name,
        "model_role": role,
        "fixture_key": key,
        "outcome": outcome,
    }
    trace = safe_trace(request.headers.get("x-trace-id", "").strip())
    if trace is not None:
        fields["trace_id"] = trace
    if decision.kind == "internal":
        log.error("ответ мока", **fields)
        return
    log.info("ответ мока", **fields)


def safe_trace(value: str) -> str | None:
    if value and _TRACE.fullmatch(value):
        return value
    return None


if __name__ == "__main__":
    main()
