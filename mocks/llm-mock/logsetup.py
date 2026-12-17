"""Структурные JSON-логи llm-mock."""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, MutableMapping
from datetime import UTC, datetime
from typing import Any, NoReturn

import structlog

SERVICE_NAME = "llm-mock"


def rfc3339nano(moment: datetime | None = None) -> str:
    current = moment or datetime.now(UTC)
    if current.tzinfo is None:
        current = current.replace(tzinfo=UTC)
    current = current.astimezone(UTC)
    nanos = f"{current.microsecond:06d}000"
    return current.strftime("%Y-%m-%dT%H:%M:%S.") + nanos + "Z"


def emit_config_invalid(message: str, service: str = SERVICE_NAME) -> NoReturn:
    line = {
        "ts": rfc3339nano(),
        "level": "error",
        "service": service,
        "msg": message,
        "code": "CONFIG_INVALID",
    }
    sys.stdout.write(json.dumps(line, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    raise SystemExit(1)


def _add_timestamp(
    _logger: Any, _method: str, event_dict: MutableMapping[str, Any]
) -> dict[str, Any]:
    event_dict["ts"] = rfc3339nano()
    return dict(event_dict)


def _order(_logger: Any, _method: str, event_dict: MutableMapping[str, Any]) -> dict[str, Any]:
    msg = event_dict.pop("event", "")
    level = event_dict.pop("level", "info")
    if level == "warning":
        level = "warn"
    ordered: dict[str, Any] = {
        "ts": event_dict.pop("ts", rfc3339nano()),
        "level": level,
        "service": SERVICE_NAME,
        "msg": msg,
    }
    for key in ("trace_id", "tenant_id", "service_id", "job_id", "step", "event_type"):
        if key in event_dict:
            ordered[key] = event_dict.pop(key)
    ordered.update(event_dict)
    return ordered


def configure_logging(level: str, service: str = SERVICE_NAME) -> None:
    numeric = {"debug": 10, "info": 20, "warn": 30, "error": 40}[level]

    def order_with_service(
        _logger: Any, method: str, event_dict: MutableMapping[str, Any]
    ) -> Mapping[str, Any]:
        ordered = _order(_logger, method, event_dict)
        ordered["service"] = service
        return ordered

    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            _add_timestamp,
            order_with_service,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(numeric),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=False,
    )
