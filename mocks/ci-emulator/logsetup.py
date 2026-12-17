"""Структурные JSON-логи процесса профиля test."""

from __future__ import annotations

import json
import sys
from collections.abc import MutableMapping
from datetime import UTC, datetime
from typing import Any, NoReturn

import structlog


def rfc3339nano() -> str:
    current = datetime.now(UTC)
    return current.strftime("%Y-%m-%dT%H:%M:%S.") + f"{current.microsecond:06d}000Z"


def emit_config_invalid(message: str, service: str) -> NoReturn:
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


def configure_logging(level: str, service: str) -> None:
    numeric = {"debug": 10, "info": 20, "warn": 30, "error": 40}[level]

    def order(_logger: Any, _method: str, event_dict: MutableMapping[str, Any]) -> dict[str, Any]:
        msg = event_dict.pop("event", "")
        log_level = event_dict.pop("level", "info")
        if log_level == "warning":
            log_level = "warn"
        ordered: dict[str, Any] = {
            "ts": event_dict.pop("ts", rfc3339nano()),
            "level": log_level,
            "service": service,
            "msg": msg,
        }
        ordered.update(event_dict)
        return ordered

    def add_ts(_logger: Any, _method: str, event_dict: MutableMapping[str, Any]) -> dict[str, Any]:
        event_dict["ts"] = rfc3339nano()
        return dict(event_dict)

    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            add_ts,
            order,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(numeric),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        cache_logger_on_first_use=False,
    )
