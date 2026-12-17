"""AC-INFRA-002. Профиль test поднимает мок, мост, эмулятор и демо A, B, C."""

from __future__ import annotations

import json

from compose_cli import COMPOSE, ROOT, run

PROBE = """
import urllib.request
checks = [
    ("http://llm-mock:8090/healthz", "json"),
    ("http://llm-bridge:8091/healthz", "json"),
    ("http://ci-emulator:8092/healthz", "json"),
    ("http://demo-a:8080/healthz", "text"),
    ("http://demo-b:8080/healthz", "text"),
    ("http://demo-c:9090/healthz", "text"),
]
for url, kind in checks:
    with urllib.request.urlopen(url, timeout=5) as resp:
        print(resp.status, kind, resp.read().decode())
"""


def test_ac_infra_002_profile_answers(profile: None) -> None:
    del profile
    rendered = run([*COMPOSE, "config", "--format", "json"])
    assert rendered.returncode == 0, rendered.stderr
    document = json.loads(rendered.stdout)
    for name in (
        "llm-mock",
        "llm-bridge",
        "ci-emulator",
        "demo-a",
        "demo-b",
        "demo-c",
    ):
        service = document["services"][name]
        assert service.get("ports") in (None, [])
    probed = run(
        [
            *COMPOSE,
            "exec",
            "-T",
            "llm-mock",
            "python",
            "-c",
            PROBE,
        ]
    )
    assert probed.returncode == 0, probed.stderr
    lines = [line for line in probed.stdout.splitlines() if line]
    assert len(lines) == 6
    for line in lines[:3]:
        status, kind, body = line.split(" ", 2)
        assert status == "200"
        assert kind == "json"
        assert json.loads(body)["status"] == "ok"
    for line in lines[3:]:
        status, kind, body = line.split(" ", 2)
        assert status == "200"
        assert kind == "text"
        assert body.strip() == "ok"
    assert ROOT.joinpath("compose.yaml").is_file()
