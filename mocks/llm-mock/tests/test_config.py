"""Старт падает на неразбираемом env и пишет CONFIG_INVALID без значения."""

from __future__ import annotations

from pathlib import Path

import pytest

from config import Config, parse_addr, require_fixtures


def test_defaults() -> None:
    cfg = Config.load({})
    assert cfg.host == "0.0.0.0"
    assert cfg.port == 8090
    assert cfg.fixtures == Path("/fixtures")
    assert cfg.embedding_dim == 1024
    assert cfg.log_level == "info"


def test_explicit_addr_and_level() -> None:
    cfg = Config.load(
        {
            "DAAS_LLM_MOCK_ADDR": "127.0.0.1:9000",
            "DAAS_LLM_MOCK_FIXTURES": "fixtures",
            "DAAS_EMBEDDING_DIM": "1024",
            "DAAS_LOG_LEVEL": "warn",
        }
    )
    assert (cfg.host, cfg.port) == ("127.0.0.1", 9000)
    assert cfg.fixtures == Path("fixtures")
    assert cfg.log_level == "warn"


@pytest.mark.parametrize(
    "env",
    [
        {"DAAS_EMBEDDING_DIM": "512"},
        {"DAAS_EMBEDDING_DIM": ""},
        {"DAAS_LLM_MOCK_ADDR": "bad"},
        {"DAAS_LLM_MOCK_ADDR": ":0"},
        {"DAAS_LLM_MOCK_ADDR": ":65536"},
        {"DAAS_LLM_MOCK_ADDR": "host:"},
        {"DAAS_LOG_LEVEL": "verbose"},
    ],
)
def test_invalid_env_exits_without_value(
    env: dict[str, str], capsys: pytest.CaptureFixture[str]
) -> None:
    secret = "super-secret-token"
    poisoned = {key: (value + secret if value else secret) for key, value in env.items()}
    with pytest.raises(SystemExit) as caught:
        Config.load(poisoned)
    assert caught.value.code == 1
    logged = capsys.readouterr().out
    assert "CONFIG_INVALID" in logged
    assert secret not in logged


def test_parse_addr_colon_port() -> None:
    assert parse_addr(":8090") == ("0.0.0.0", 8090)


def test_missing_fixtures_dir(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cfg = Config(
        host="127.0.0.1",
        port=8090,
        fixtures=tmp_path / "missing",
        embedding_dim=1024,
        log_level="info",
    )
    with pytest.raises(SystemExit):
        require_fixtures(cfg)
    assert "CONFIG_INVALID" in capsys.readouterr().out
