"""Профиль test: ci-emulator отвечает на /healthz."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import Config, create_app


def test_health_port() -> None:
    cfg = Config.load({})
    assert cfg.port == 8092
    client = TestClient(create_app(cfg))
    assert client.get("/healthz").json() == {"status": "ok"}


def test_bad_addr_exits(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        Config.load({"DAAS_CI_EMULATOR_ADDR": "nope"})
    logged = capsys.readouterr().out
    assert "CONFIG_INVALID" in logged
    assert "nope" not in logged
