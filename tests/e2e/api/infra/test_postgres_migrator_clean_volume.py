"""Чистый том Postgres: daas_migrator создаёт schema_migrations. ADR-0016."""

from __future__ import annotations

import subprocess
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
CONTAINER = "daas-pg-migrator-clean"
DB_NAME = "daas_clean"
ROLE_PASSWORD = "migrator-secret"
SUPER_PASSWORD = "super-secret"


def _run(cmd: list[str], input_text: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        check=False,
        capture_output=True,
        text=True,
        input=input_text,
    )


def _logs(name: str) -> str:
    proc = _run(["docker", "logs", name])
    return proc.stdout + proc.stderr


def _wait_ready(name: str) -> None:
    deadline = time.monotonic() + 90
    last = ""
    while time.monotonic() < deadline:
        state = _run(["docker", "inspect", "-f", "{{.State.Status}}", name])
        last = _logs(name)
        status = state.stdout.strip()
        if status == "exited":
            pytest.fail(last)
        ready = _run(["docker", "exec", name, "pg_isready", "-U", "daas", "-d", DB_NAME])
        if (
            ready.returncode == 0
            and "PostgreSQL init process complete; ready for start up." in last
        ):
            return
        time.sleep(1)
    pytest.fail(last)


def _psql(name: str, sql: str, *, user: str = "daas_migrator") -> subprocess.CompletedProcess[str]:
    return _run(
        [
            "docker",
            "exec",
            "-e",
            f"PGPASSWORD={ROLE_PASSWORD}",
            name,
            "psql",
            "-v",
            "ON_ERROR_STOP=1",
            "-h",
            "127.0.0.1",
            "-U",
            user,
            "-d",
            DB_NAME,
            "-c",
            sql,
        ]
    )


@pytest.fixture
def clean_postgres() -> Iterator[str]:
    _run(["docker", "rm", "-f", CONTAINER])
    started = _run(
        [
            "docker",
            "run",
            "-d",
            "--name",
            CONTAINER,
            "-e",
            "POSTGRES_USER=daas",
            "-e",
            f"POSTGRES_PASSWORD={SUPER_PASSWORD}",
            "-e",
            f"POSTGRES_DB={DB_NAME}",
            "-e",
            f"DAAS_ROLE_PASSWORD={ROLE_PASSWORD}",
            "-v",
            (
                f"{ROOT / 'deploy' / 'postgres-init.sh'}"
                ":/docker-entrypoint-initdb.d/postgres-init.sh:ro"
            ),
            "postgres:16",
        ]
    )
    if started.returncode != 0:
        pytest.fail(started.stderr)
    try:
        _wait_ready(CONTAINER)
        yield CONTAINER
    finally:
        _run(["docker", "rm", "-f", CONTAINER])


def test_migrator_creates_schema_migrations_on_clean_volume(clean_postgres: str) -> None:
    created = _psql(
        clean_postgres,
        "CREATE TABLE public.schema_migrations ("
        "version bigint PRIMARY KEY, dirty boolean NOT NULL);",
    )
    assert created.returncode == 0, created.stderr
    privileges = _psql(
        clean_postgres,
        "SELECT has_schema_privilege('daas_migrator', 'public', 'USAGE')"
        " AND has_schema_privilege('daas_migrator', 'public', 'CREATE')"
        " AND has_database_privilege('daas_migrator', current_database(), 'CREATE');",
    )
    assert privileges.returncode == 0, privileges.stderr
    assert "t" in privileges.stdout

    rerun = _run(["docker", "exec", clean_postgres, "/docker-entrypoint-initdb.d/postgres-init.sh"])
    assert rerun.returncode == 0, rerun.stderr

    still_there = _psql(
        clean_postgres,
        "INSERT INTO public.schema_migrations (version, dirty) VALUES (1, false);",
    )
    assert still_there.returncode == 0, still_there.stderr

    ddl = (ROOT / "docs" / "data" / "postgres-ddl.sql").read_text(encoding="utf-8")
    applied = _run(
        [
            "docker",
            "exec",
            "-i",
            "-e",
            f"PGPASSWORD={ROLE_PASSWORD}",
            clean_postgres,
            "psql",
            "-v",
            "ON_ERROR_STOP=1",
            "-h",
            "127.0.0.1",
            "-U",
            "daas_migrator",
            "-d",
            DB_NAME,
        ],
        input_text=ddl,
    )
    assert applied.returncode == 0, applied.stderr
    service = _psql(clean_postgres, "SELECT to_regclass('public.service');")
    assert service.returncode == 0, service.stderr
    assert "service" in service.stdout
    public_acl = _psql(
        clean_postgres,
        "SELECT count(*) FROM ("
        " SELECT (aclexplode(nspacl)).grantee AS grantee"
        " FROM pg_namespace WHERE nspname = 'public'"
        ") AS acl WHERE grantee = 0;",
    )
    assert public_acl.returncode == 0, public_acl.stderr
    numbers = [line.strip() for line in public_acl.stdout.splitlines() if line.strip().isdigit()]
    assert numbers == ["0"], public_acl.stdout
    readable = _psql(clean_postgres, "SELECT count(*) FROM public.service;", user="daas_core")
    assert readable.returncode == 0, readable.stderr
    rerun_after_ddl = _run(
        ["docker", "exec", clean_postgres, "/docker-entrypoint-initdb.d/postgres-init.sh"]
    )
    assert rerun_after_ddl.returncode == 0, rerun_after_ddl.stderr
