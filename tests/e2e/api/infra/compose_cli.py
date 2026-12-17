"""Вызов docker compose профиля test."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
COMPOSE = ["docker", "compose", "-p", "daas", "--profile", "test"]
SERVICES = [
    "llm-mock",
    "llm-bridge",
    "ci-emulator",
    "demo-a",
    "demo-b",
    "demo-c",
]


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env.setdefault("DAAS_PROFILE", "test")
    env.setdefault("DAAS_CLOCK_NOW", "2026-12-02T00:00:00Z")
    env.setdefault("DAAS_STALE_AFTER_DAYS", "90")
    env.setdefault("DAAS_LLM_PROVIDER", "mock")
    env.setdefault("DAAS_NGINX_BRIDGE_CONF", "./deploy/nginx-bridge.conf")
    return subprocess.run(
        cmd,
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
        env=env,
    )


def ensure_bridge_forwarding() -> None:
    """На части хостов legacy FORWARD DROP не пускает трафик моста daas.

    Обычный Docker принимает его сам. Если demo-a уже виден из llm-mock,
    правило не добавляется.
    """
    if _reachable("http://demo-a:8080/healthz"):
        return
    inspected = run(["docker", "network", "inspect", "daas", "-f", "{{.Id}}"])
    if inspected.returncode != 0 or len(inspected.stdout.strip()) < 12:
        return
    bridge = "br-" + inspected.stdout.strip()[:12]
    run(
        [
            "sudo",
            "-n",
            "iptables-legacy",
            "-C",
            "FORWARD",
            "-i",
            bridge,
            "-o",
            bridge,
            "-j",
            "ACCEPT",
        ]
    )
    if not _reachable("http://demo-a:8080/healthz"):
        run(
            [
                "sudo",
                "-n",
                "iptables-legacy",
                "-I",
                "FORWARD",
                "-i",
                bridge,
                "-o",
                bridge,
                "-j",
                "ACCEPT",
            ]
        )


def _reachable(url: str) -> bool:
    probed = run(
        [
            *COMPOSE,
            "exec",
            "-T",
            "llm-mock",
            "python",
            "-c",
            f"import urllib.request; urllib.request.urlopen({url!r}, timeout=3).read()",
        ]
    )
    return probed.returncode == 0
