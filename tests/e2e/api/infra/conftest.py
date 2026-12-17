"""Подъем профиля test для AC-INFRA-002 и AC-INFRA-018."""

from __future__ import annotations

from collections.abc import Iterator

import pytest

from compose_cli import COMPOSE, SERVICES, ensure_bridge_forwarding, run


@pytest.fixture(scope="module")
def profile() -> Iterator[None]:
    up = run([*COMPOSE, "up", "-d", "--build", "--wait", "--wait-timeout", "180", *SERVICES])
    if up.returncode != 0:
        down = run([*COMPOSE, "down", "--remove-orphans"])
        pytest.fail(up.stdout + up.stderr + down.stderr)
    ensure_bridge_forwarding()
    try:
        yield
    finally:
        run([*COMPOSE, "down", "--remove-orphans"])
