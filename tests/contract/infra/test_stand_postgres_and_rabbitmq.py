"""Права daas_migrator и пин RabbitMQ >= 4.4.1. ADR-0016, ADR-0005, AC-INFRA-013."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]

BASE_MEMORY = {
    "postgres": "512m",
    "qdrant": "1024m",
    "rabbitmq": "384m",
    "nginx": "64m",
    "core": "256m",
    "analyzer": "1024m",
    "frontend": "64m",
    "mcp": "256m",
}

RABBIT_IMAGE = re.compile(
    r"rabbitmq:(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)-management@sha256:(?P<digest>[0-9a-f]{64})"
)


def test_postgres_init_grants_migrator_on_public_and_database() -> None:
    text = (ROOT / "deploy" / "postgres-init.sh").read_text(encoding="utf-8")
    assert 'if [ -z "${DAAS_ROLE_PASSWORD:-}" ]' in text
    assert "<<'SQL'" in text
    assert "WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = role_name)" in text
    for role in ("daas_migrator", "daas_core", "daas_analyzer"):
        assert role in text
    assert "ALTER SCHEMA public OWNER TO daas_migrator;" in text
    assert "GRANT USAGE, CREATE ON SCHEMA public TO daas_migrator;" in text
    assert "format('GRANT CREATE ON DATABASE %I TO daas_migrator', :'db_name')" in text
    assert r"\gexec" in text
    assert '-v db_name="$POSTGRES_DB"' in text
    assert "GRANT CREATE ON DATABASE daas" not in text
    assert "change-me" not in text


def test_postgres_init_requires_role_password() -> None:
    env = os.environ.copy()
    env.pop("DAAS_ROLE_PASSWORD", None)
    env["POSTGRES_USER"] = "daas"
    env["POSTGRES_DB"] = "daas"
    proc = subprocess.run(
        ["sh", str(ROOT / "deploy" / "postgres-init.sh")],
        check=False,
        capture_output=True,
        text=True,
        env=env,
        cwd=ROOT,
    )
    assert proc.returncode == 1
    assert "DAAS_ROLE_PASSWORD is required" in proc.stderr


def test_rabbitmq_image_is_pinned_at_least_4_4_1() -> None:
    document = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
    image = document["services"]["rabbitmq"]["image"]
    matched = RABBIT_IMAGE.fullmatch(image)
    assert matched, image
    version = tuple(int(matched.group(name)) for name in ("major", "minor", "patch"))
    assert version >= (4, 4, 1)


def test_rabbitmq_healthcheck_uses_check_running() -> None:
    document = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
    service = document["services"]["rabbitmq"]
    assert service["healthcheck"]["test"] == [
        "CMD-SHELL",
        "rabbitmq-diagnostics -q check_running",
    ]
    assert service["healthcheck"]["interval"] == "5s"
    assert service["healthcheck"]["timeout"] == "3s"
    assert service["healthcheck"]["retries"] == 20
    assert "rabbitmq-diagnostics -q ping" not in (ROOT / "compose.yaml").read_text(encoding="utf-8")


def test_base_memory_limits_stay_on_ac_infra_013() -> None:
    document = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
    services = document["services"]
    for name, memory in BASE_MEMORY.items():
        limits = services[name]["deploy"]["resources"]["limits"]
        assert limits == {"memory": memory}
