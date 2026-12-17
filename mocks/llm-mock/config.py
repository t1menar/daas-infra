"""Конфиг llm-mock только из переменных окружения."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from logsetup import emit_config_invalid

DEFAULT_ADDR = ":8090"
DEFAULT_FIXTURES = "/fixtures"
DEFAULT_DIM = 1024
DEFAULT_LEVEL = "info"
LEVELS = frozenset({"debug", "info", "warn", "error"})


@dataclass(frozen=True)
class Config:
    host: str
    port: int
    fixtures: Path
    embedding_dim: int
    log_level: str

    @staticmethod
    def load(env: Mapping[str, str] | None = None) -> Config:
        source = os.environ if env is None else env
        return Config(
            host=parse_addr(source.get("DAAS_LLM_MOCK_ADDR", DEFAULT_ADDR))[0],
            port=parse_addr(source.get("DAAS_LLM_MOCK_ADDR", DEFAULT_ADDR))[1],
            fixtures=Path(source.get("DAAS_LLM_MOCK_FIXTURES", DEFAULT_FIXTURES)),
            embedding_dim=parse_dim(source.get("DAAS_EMBEDDING_DIM", str(DEFAULT_DIM))),
            log_level=parse_level(source.get("DAAS_LOG_LEVEL", DEFAULT_LEVEL)),
        )


def parse_addr(raw: str) -> tuple[str, int]:
    text = raw.strip()
    if text.startswith(":"):
        host = "0.0.0.0"
        port_text = text[1:]
    else:
        host, sep, port_text = text.rpartition(":")
        if sep == "" or host == "":
            emit_config_invalid("DAAS_LLM_MOCK_ADDR не разбирается")
    if not port_text.isdigit():
        emit_config_invalid("DAAS_LLM_MOCK_ADDR не разбирается")
    port = int(port_text)
    if port < 1 or port > 65535:
        emit_config_invalid("DAAS_LLM_MOCK_ADDR не разбирается")
    return host, port


def parse_dim(raw: str) -> int:
    if raw != str(DEFAULT_DIM):
        emit_config_invalid("DAAS_EMBEDDING_DIM должен быть 1024")
    return DEFAULT_DIM


def parse_level(raw: str) -> str:
    if raw not in LEVELS:
        emit_config_invalid("DAAS_LOG_LEVEL недопустим")
    return raw


def require_fixtures(cfg: Config) -> None:
    if not cfg.fixtures.is_dir():
        emit_config_invalid("каталог фикстур не найден")
