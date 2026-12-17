"""Профиль test: llm-bridge отвечает на /healthz."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app import Config, create_app


def test_health() -> None:
    client = TestClient(create_app(Config.load({})))
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_bad_level_exits(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        Config.load({"DAAS_LOG_LEVEL": "super-secret-token"})
    logged = capsys.readouterr().out
    assert "super-secret-token" not in logged
    assert "CONFIG_INVALID" in logged
