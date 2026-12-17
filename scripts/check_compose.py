#!/usr/bin/env python3
"""Статическая сверка compose.yaml, Nginx и definitions RabbitMQ со спекой."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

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
TEST_MEMORY = {
    "llm-mock": "128m",
    "llm-bridge": "128m",
    "ci-emulator": "64m",
    "demo-a": "64m",
    "demo-b": "64m",
    "demo-c": "64m",
}
HEALTH = {
    "postgres": "pg_isready -U daas -d daas",
    "qdrant": (
        'bash -c \'exec 3<>/dev/tcp/127.0.0.1/6333 && printf "GET /readyz HTTP/1.1\\r\\n'
        'Host: 127.0.0.1\\r\\nConnection: close\\r\\n\\r\\n" >&3 && grep -q "200 OK" <&3\''
    ),
    "rabbitmq": "rabbitmq-diagnostics -q check_running",
    "nginx": "wget -q -O - http://127.0.0.1/healthz",
}
JOB_QUEUES = ("q.init", "q.update", "q.reanalyze", "q.diagnose", "q.index", "q.resolve")
BINDINGS = {
    "q.init": ("daas.jobs", "job.init"),
    "q.update": ("daas.jobs", "job.update"),
    "q.reanalyze": ("daas.jobs", "job.reanalyze"),
    "q.diagnose": ("daas.jobs", "job.diagnose"),
    "q.index": ("daas.jobs", "job.index"),
    "q.resolve": ("daas.jobs", "job.resolve"),
    "q.retry": ("daas.retry", "job.#"),
    "q.dlq": ("daas.dlx", "dlq.job"),
}


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def memory_of(service: dict) -> str | None:
    limits = service.get("deploy", {}).get("resources", {}).get("limits", {})
    value = limits.get("memory")
    return value if isinstance(value, str) else None


def command_of(service: dict) -> str:
    test = service.get("healthcheck", {}).get("test")
    if isinstance(test, list) and len(test) == 2 and test[0] == "CMD-SHELL":
        return str(test[1])
    return ""


def check_services(doc: dict, errors: list[str]) -> None:
    services = doc.get("services")
    if not isinstance(services, dict):
        fail(errors, "compose.yaml: нет services")
        return
    for name, expected in BASE_MEMORY.items():
        service = services.get(name)
        if not isinstance(service, dict):
            fail(errors, f"{name}: нет сервиса базового профиля")
            continue
        if service.get("profiles"):
            fail(errors, f"{name}: базовый сервис не должен иметь profiles")
        limits = service.get("deploy", {}).get("resources", {}).get("limits", {})
        if list(limits) != ["memory"]:
            fail(errors, f"{name}: deploy.resources.limits должен содержать только memory")
        if memory_of(service) != expected:
            fail(errors, f"{name}: память {memory_of(service)}, ожидается {expected}")
        reservations = service.get("deploy", {}).get("resources", {}).get("reservations")
        if reservations:
            fail(errors, f"{name}: reservations запрещены")
    for name, expected in TEST_MEMORY.items():
        service = services.get(name)
        if not isinstance(service, dict):
            fail(errors, f"{name}: нет сервиса профиля test")
            continue
        if service.get("profiles") != ["test"]:
            fail(errors, f"{name}: profiles должен быть [test]")
        limits = service.get("deploy", {}).get("resources", {}).get("limits", {})
        if list(limits) != ["memory"]:
            fail(errors, f"{name}: deploy.resources.limits должен содержать только memory")
        if memory_of(service) != expected:
            fail(errors, f"{name}: память {memory_of(service)}, ожидается {expected}")
    base_sum = 0
    test_sum = 0
    for name, raw in {**BASE_MEMORY, **TEST_MEMORY}.items():
        number = int(raw.removesuffix("m"))
        if name in BASE_MEMORY:
            base_sum += number
        else:
            test_sum += number
    if base_sum != 3584 or test_sum != 512:
        fail(errors, f"сумма памяти {base_sum}+{test_sum}, ожидается 3584+512")

    images = {
        "postgres": "postgres:16",
        "qdrant": "qdrant/qdrant:v1.12.5",
        "rabbitmq": (
            "rabbitmq:4.4.2-management"
            "@sha256:55a4d0c7057da93a9888eaba861745a673c863b6fd161e2bb01f0de4802c1df5"
        ),
        "nginx": "nginx:1.27-alpine",
    }
    for name, image in images.items():
        if services.get(name, {}).get("image") != image:
            fail(errors, f"{name}: образ {services.get(name, {}).get('image')}, ожидается {image}")

    for name, command in HEALTH.items():
        service = services.get(name, {})
        health = service.get("healthcheck", {})
        if command_of(service) != command:
            fail(errors, f"{name}: healthcheck test не совпал со спекой: {command_of(service)!r}")
        if health.get("interval") != "5s" or health.get("timeout") != "3s" or health.get("retries") != 20:
            fail(errors, f"{name}: интервал healthcheck должен быть 5s/3s/20")

    for name in ("core", "analyzer"):
        deps = services.get(name, {}).get("depends_on", {})
        for dep in ("postgres", "qdrant", "rabbitmq"):
            condition = deps.get(dep, {}).get("condition") if isinstance(deps.get(dep), dict) else None
            if condition != "service_healthy":
                fail(errors, f"{name}: зависимость {dep} должна быть service_healthy")

    contexts = {
        "core": "../daas-core",
        "analyzer": "../daas-analyzer",
        "frontend": "../daas-frontend",
        "mcp": "../daas-mcp",
        "demo-a": "./demo-services/a-checkout",
        "demo-b": "./demo-services/b-inventory",
        "demo-c": "./demo-services/c-billing",
    }
    for name, context in contexts.items():
        build = services.get(name, {}).get("build", {})
        actual = build.get("context") if isinstance(build, dict) else build
        if actual != context:
            fail(errors, f"{name}: build context {actual}, ожидается {context}")

    nginx = services.get("nginx", {})
    ports = nginx.get("ports") or []
    if "8080:80" not in [str(item) for item in ports]:
        fail(errors, "nginx: порт хоста должен быть 8080:80")
    rabbit_ports = [str(item) for item in (services.get("rabbitmq", {}).get("ports") or [])]
    if "15672:15672" not in rabbit_ports:
        fail(errors, "rabbitmq: порт management должен быть 15672:15672")
    if services.get("analyzer", {}).get("volumes") != ["./.demo-work:/demo:rw"]:
        fail(errors, "analyzer: нужен том ./.demo-work:/demo:rw и только он")
    bridge_volumes = services.get("llm-bridge", {}).get("volumes") or []
    if "${DAAS_BRIDGE_HOST_DIR:-./.bridge}:/bridge" not in [str(item) for item in bridge_volumes]:
        fail(errors, "llm-bridge: том моста не совпал со спекой")
    if doc.get("networks", {}).get("daas", {}).get("name") != "daas":
        fail(errors, "сеть должна называться daas")


def check_nginx(errors: list[str]) -> None:
    nginx = (ROOT / "deploy" / "nginx.conf").read_text(encoding="utf-8")
    bridge = (ROOT / "deploy" / "nginx-bridge.conf").read_text(encoding="utf-8")
    off = (ROOT / "deploy" / "nginx-bridge-off.conf").read_text(encoding="utf-8")
    required = [
        "location = /healthz",
        "return 200 'ok';",
        "location /internal/",
        "return 404;",
        "location = /api/healthz",
        "proxy_pass http://$daas_core_health/healthz;",
        "location = /api/v1/events",
        "proxy_buffering off;",
        "proxy_read_timeout 3600s;",
        "location /api/",
        "proxy_pass http://$daas_core;",
        "location = /mcp/healthz",
        "proxy_pass http://$daas_mcp_health/healthz;",
        "location /mcp/",
        "proxy_pass http://$daas_mcp;",
        "include /etc/nginx/conf.d/daas-bridge.conf;",
        "location /",
        "proxy_pass http://$daas_frontend;",
        "log_format json_daas",
        '"ts":"$time_iso8601"',
        '"status":$status',
        '"method":"$request_method"',
        '"uri":"$request_uri"',
        '"request_time":$request_time',
    ]
    for snippet in required:
        if snippet not in nginx:
            fail(errors, f"nginx.conf: нет фрагмента {snippet}")
    internal_at = nginx.find("location /internal/")
    root_at = nginx.find("location / {")
    if internal_at < 0 or root_at < 0 or internal_at > root_at:
        fail(errors, "location /internal/ должен стоять раньше location /")
    for snippet in (
        "location = /bridge/healthz",
        "proxy_pass http://$daas_bridge_health/healthz;",
        "location /bridge/",
        "proxy_pass http://$daas_bridge;",
        "llm-bridge:8091",
    ):
        if snippet not in bridge:
            fail(errors, f"nginx-bridge.conf: нет фрагмента {snippet}")
    if "proxy_pass" in off or "location" in off:
        fail(errors, "nginx-bridge-off.conf не должен добавлять маршруты")


def check_rabbit(errors: list[str]) -> None:
    path = ROOT / "deploy" / "rabbitmq-definitions.json"
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(errors, f"rabbitmq-definitions.json: не JSON: {exc.msg}")
        return
    names = {item.get("name") for item in doc.get("exchanges", [])}
    if names != {"daas.jobs", "daas.retry", "daas.dlx"}:
        fail(errors, f"обмены {names}")
    for exchange in doc.get("exchanges", []):
        if exchange.get("type") != "topic" or exchange.get("durable") is not True:
            fail(errors, f"обмен {exchange.get('name')} должен быть durable topic")
    queues = {item.get("name"): item for item in doc.get("queues", [])}
    expected_queues = set(BINDINGS)
    if set(queues) != expected_queues:
        fail(errors, f"очереди {set(queues)}")
    retry = queues.get("q.retry", {})
    if retry.get("arguments", {}).get("x-dead-letter-exchange") != "daas.jobs":
        fail(errors, "q.retry должна dead-letter в daas.jobs")
    if "x-dead-letter-routing-key" in retry.get("arguments", {}):
        fail(errors, "q.retry не должна подменять routing key")
    bindings = {
        (item.get("destination"), item.get("source"), item.get("routing_key"))
        for item in doc.get("bindings", [])
    }
    for queue, (source, key) in BINDINGS.items():
        if (queue, source, key) not in bindings:
            fail(errors, f"нет привязки {queue} <- {source} {key}")
    policies = doc.get("policies") or []
    if len(policies) != 1:
        fail(errors, "нужна одна политика consumer_timeout")
        return
    policy = policies[0]
    if policy.get("definition", {}).get("consumer-timeout") != 1800000:
        fail(errors, "consumer-timeout по умолчанию должен быть 1800000")
    if policy.get("apply-to") != "queues":
        fail(errors, "политика применяется к очередям")
    pattern = policy.get("pattern", "")
    for queue in JOB_QUEUES:
        short = queue.removeprefix("q.")
        if short not in pattern:
            fail(errors, f"политика не покрывает {queue}")
    if "retry" in pattern or "dlq" in pattern:
        fail(errors, "политика consumer_timeout только для очередей jobs")


def check_postgres_script(errors: list[str]) -> None:
    text = (ROOT / "deploy" / "postgres-init.sh").read_text(encoding="utf-8")
    if "change-me" in text:
        fail(errors, "postgres-init.sh не должен хранить пароль")
    for role in ("daas_migrator", "daas_core", "daas_analyzer"):
        if role not in text:
            fail(errors, f"postgres-init.sh не создаёт {role}")
    if "DAAS_ROLE_PASSWORD" not in text:
        fail(errors, "postgres-init.sh должен читать DAAS_ROLE_PASSWORD")
    if "ALTER SCHEMA public OWNER TO daas_migrator;" not in text:
        fail(errors, "postgres-init.sh не передаёт схему public роли daas_migrator")
    if "GRANT USAGE, CREATE ON SCHEMA public TO daas_migrator;" not in text:
        fail(errors, "postgres-init.sh не выдаёт USAGE, CREATE на схеме public")
    grant_db = "format('GRANT CREATE ON DATABASE %I TO daas_migrator', :'db_name')"
    if grant_db not in text or '-v db_name="$POSTGRES_DB"' not in text:
        fail(errors, "postgres-init.sh не выдаёт CREATE на базе из POSTGRES_DB")


def main() -> int:
    errors: list[str] = []
    try:
        doc = yaml.safe_load((ROOT / "compose.yaml").read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"compose.yaml: {exc}")
        return 1
    if not isinstance(doc, dict):
        print("compose.yaml: не документ")
        return 1
    check_services(doc, errors)
    check_nginx(errors)
    check_rabbit(errors)
    check_postgres_script(errors)
    if errors:
        print("\n".join(errors))
        return 1
    print("check_compose: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
