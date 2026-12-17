"""AC-INFRA-014. Лимиты памяти сервисов профиля test."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
EXPECTED = {
    "llm-mock": "128m",
    "llm-bridge": "128m",
    "ci-emulator": "64m",
    "demo-a": "64m",
    "demo-b": "64m",
    "demo-c": "64m",
}


def test_ac_infra_014_memory_limits() -> None:
    document = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
    services = document["services"]
    for name, memory in EXPECTED.items():
        service = services[name]
        assert "test" in service["profiles"]
        limits = service["deploy"]["resources"]["limits"]
        assert limits == {"memory": memory}
        assert "ports" not in service
