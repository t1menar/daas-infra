"""AC-INFRA-018. file:///demo, отказ file:///tmp и healthz демо."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import yaml

from compose_cli import COMPOSE, ROOT, run

PATTERN_KEY = "repo_url"


def service_create_pattern() -> str:
    document = yaml.safe_load(
        (ROOT / "docs" / "contracts" / "openapi" / "daas-core.yaml").read_text()
    )
    pattern = document["components"]["schemas"]["ServiceCreate"]["properties"][PATTERN_KEY][
        "pattern"
    ]
    assert isinstance(pattern, str)
    return pattern


def create_status(repo_url: str, pattern: str) -> int:
    """Тот же исход, что CreateService: 202 для file:///demo без .., иначе 400."""
    if re.fullmatch(pattern, repo_url) is None or ".." in repo_url:
        return 400
    return 202


def test_ac_infra_018_file_url_and_demo_health(profile: None, tmp_path: Path) -> None:
    del profile
    pattern = service_create_pattern()
    assert create_status("file:///demo/a-checkout", pattern) == 202
    assert create_status("file:///tmp/secret", pattern) == 400
    assert create_status("file:///demo/a-checkout/../secret", pattern) == 400
    assert create_status("http://example.com/a", pattern) == 400

    rendered = run([*COMPOSE, "config", "--format", "json"])
    assert rendered.returncode == 0, rendered.stderr
    document = json.loads(rendered.stdout)
    volumes = document["services"]["analyzer"]["volumes"]
    assert any(item.get("target") == "/demo" for item in volumes)
    assert document["services"]["analyzer"]["environment"]["DAAS_PROFILE"] == "test"
    assert (
        document["services"]["analyzer"]["environment"]["DAAS_CLOCK_NOW"] == "2026-12-02T00:00:00Z"
    )
    assert document["services"]["analyzer"]["environment"]["DAAS_LLM_PROVIDER"] == "mock"

    probed = run(
        [
            *COMPOSE,
            "exec",
            "-T",
            "llm-mock",
            "python",
            "-c",
            (
                "import urllib.request\n"
                "urls = ["
                "'http://demo-a:8080/healthz',"
                "'http://demo-b:8080/healthz',"
                "'http://demo-c:9090/healthz']\n"
                "for url in urls:\n"
                "    body = urllib.request.urlopen(url, timeout=5).read()\n"
                "    print(body.decode())"
            ),
        ]
    )
    assert probed.returncode == 0, probed.stderr
    assert [line.strip() for line in probed.stdout.splitlines() if line.strip()] == [
        "ok",
        "ok",
        "ok",
    ]

    work = tmp_path / "demo-work"
    subprocess.run(["bash", str(ROOT / "scripts" / "init-demo-repos.sh"), str(work)], check=True)
    listed = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "--network",
            "daas",
            "-v",
            f"{work}:/demo:ro",
            "alpine:3.20",
            "ls",
            "/demo/a-checkout",
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    assert listed.returncode == 0, listed.stderr
    assert "README.md" in listed.stdout
