"""Каркас профиля test: GET /healthz. Протокол эмулятора делает задача T-INFRA-006."""

from __future__ import annotations

import os
from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Any

import structlog
import uvicorn
from fastapi import FastAPI

from logsetup import configure_logging, emit_config_invalid

SERVICE = "ci-emulator"
ADDR_ENV = "DAAS_CI_EMULATOR_ADDR"
DEFAULT_ADDR = ":8092"


@dataclass(frozen=True)
class Config:
    host: str
    port: int
    log_level: str

    @staticmethod
    def load(env: Mapping[str, str] | None = None) -> Config:
        source = os.environ if env is None else env
        host, port = _parse_addr(source.get(ADDR_ENV, DEFAULT_ADDR))
        level = source.get("DAAS_LOG_LEVEL", "info")
        if level not in {"debug", "info", "warn", "error"}:
            emit_config_invalid("DAAS_LOG_LEVEL недопустим", SERVICE)
        return Config(host=host, port=port, log_level=level)


def _parse_addr(raw: str) -> tuple[str, int]:
    text = raw.strip()
    if text.startswith(":"):
        host = "0.0.0.0"
        port_text = text[1:]
    else:
        host, sep, port_text = text.rpartition(":")
        if sep == "" or host == "":
            emit_config_invalid(f"{ADDR_ENV} не разбирается", SERVICE)
    if not port_text.isdigit():
        emit_config_invalid(f"{ADDR_ENV} не разбирается", SERVICE)
    port = int(port_text)
    if port < 1 or port > 65535:
        emit_config_invalid(f"{ADDR_ENV} не разбирается", SERVICE)
    return host, port


def create_app(cfg: Config) -> FastAPI:
    configure_logging(cfg.log_level, SERVICE)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    return app


def main() -> None:
    cfg = Config.load()
    configure_logging(cfg.log_level, SERVICE)
    structlog.get_logger().info("процесс запущен", port=cfg.port)
    uvicorn.run(
        create_app(cfg),
        host=cfg.host,
        port=cfg.port,
        access_log=False,
        log_config=_QUIET_LOG,
    )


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


if __name__ == "__main__":
    main()
