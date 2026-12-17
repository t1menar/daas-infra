#!/usr/bin/env python3
"""Пишет деревья demo-services и фикстуры мока. Запускается вручную, результат коммитится."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo-services"
FIX = ROOT / "mocks" / "llm-mock" / "fixtures"

META = {"archived": False, "last_commit_at": "2026-12-01T00:00:00Z"}

README = [
    "Сервис ведёт свою работу и хранит данные.",
    "Описание написано на русском языке.",
    "Этот файл служит опорой шага документации.",
    "Клиенты и контракты лежат рядом с этим файлом.",
    "База и брокер указаны в паспорте сервиса.",
    "Инициализация на моке читает фикстуру по имени сервиса.",
    "Строка семь нужна, чтобы в файле было достаточно строк.",
    "Строка восемь описывает порт сервиса.",
    "Строка девять описывает контракт.",
    "Строка десять описывает клиентов.",
    "Строка одиннадцать описывает хранение.",
    "Строка двенадцать завершает обзор.",
]


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    path.chmod(0o644)


def readme(path: Path, first: str) -> None:
    lines = [first, *README[1:]]
    write(path, "\n".join(lines) + "\n")


def go_file(path: Path, body: str) -> None:
    lines = [body, *[f"// строка {i}" for i in range(2, 13)]]
    write(path, "\n".join(lines) + "\n")


def integ(items, databases, brokers, fingerprints):
    return {
        "integrations": items,
        "databases": databases,
        "brokers": brokers,
        "fingerprints": fingerprints,
        "key_env": [],
    }


def call(kind, method, endpoint, desc, fingerprint, hint, **extra):
    row = {
        "kind": kind,
        "sync_mode": "async" if kind == "broker" else "sync",
        "method": method,
        "endpoint": endpoint,
        "description_ru": desc,
        "fingerprint": fingerprint,
        "confidence_hint": hint,
        "code_path": "README.md",
        "code_start": 1,
        "code_end": 12,
    }
    row.update(extra)
    return row


def main() -> None:
    readme(DEMO / "a-checkout" / "README.md", "Сервис checkout принимает заказ покупателя.")
    write(DEMO / "a-checkout" / "daas-meta.json", json.dumps(META, ensure_ascii=False) + "\n")
    write(DEMO / "a-checkout" / "go.mod", "module checkout\n\ngo 1.23\n")
    go_file(
        DEMO / "a-checkout" / "cmd" / "checkout" / "main.go",
        "package main // checkout слушает :8080",
    )
    go_file(
        DEMO / "a-checkout" / "internal" / "client" / "inventory.go",
        'package client // POST http://inventory:8080/v1/reservations',
    )
    go_file(
        DEMO / "a-checkout" / "internal" / "client" / "billing.go",
        "package client // billing.Billing/Charge",
    )
    go_file(DEMO / "a-checkout" / "internal" / "store" / "db.go", "package store // база checkout")
    write(DEMO / "a-checkout" / "api" / "openapi.yaml", "openapi: 3.0.3\ninfo:\n  title: checkout\n")

    readme(DEMO / "b-inventory" / "README.md", "Сервис inventory резервирует товар на складе.")
    write(DEMO / "b-inventory" / "daas-meta.json", json.dumps(META, ensure_ascii=False) + "\n")
    write(DEMO / "b-inventory" / "go.mod", "module inventory\n\ngo 1.23\n")
    go_file(DEMO / "b-inventory" / "cmd" / "inventory" / "main.go", "package main // inventory слушает :8080")
    go_file(
        DEMO / "b-inventory" / "internal" / "bus" / "publish.go",
        "package bus // топик stock.reserved",
    )
    go_file(DEMO / "b-inventory" / "internal" / "store" / "db.go", "package store // база inventory")
    write(DEMO / "b-inventory" / "api" / "openapi.yaml", "openapi: 3.0.3\ninfo:\n  title: inventory\n")

    readme(DEMO / "c-billing" / "README.md", "Сервис billing проводит оплату заказа.")
    write(DEMO / "c-billing" / "daas-meta.json", json.dumps(META, ensure_ascii=False) + "\n")
    write(DEMO / "c-billing" / "go.mod", "module billing\n\ngo 1.23\n")
    go_file(DEMO / "c-billing" / "cmd" / "billing" / "main.go", "package main // gRPC billing.Billing")
    write(DEMO / "c-billing" / "api" / "billing.proto", 'syntax = "proto3";\npackage billing;\nservice Billing {}\n')
    go_file(
        DEMO / "c-billing" / "internal" / "bus" / "consume.go",
        "package bus // читает stock.reserved",
    )
    go_file(
        DEMO / "c-billing" / "internal" / "client" / "fraud.go",
        "package client // POST http://fraud-detector.internal:8080/v1/check",
    )

    readme(DEMO / "fraud-detector" / "README.md", "Сервис fraud-detector проверяет платёж.")
    write(DEMO / "fraud-detector" / "daas-meta.json", json.dumps(META, ensure_ascii=False) + "\n")

    boutique = {
        "frontend": [],
        "checkoutservice": [],
        "recommendationservice": [("productcatalogservice", "hipstershop.ProductCatalogService")],
        "cartservice": [],
        "productcatalogservice": [],
        "currencyservice": [],
        "paymentservice": [],
        "shippingservice": [],
        "emailservice": [],
        "adservice": [],
    }
    outgoing = {
        "frontend": [
            ("cartservice", "hipstershop.CartService"),
            ("productcatalogservice", "hipstershop.ProductCatalogService"),
            ("currencyservice", "hipstershop.CurrencyService"),
            ("recommendationservice", "hipstershop.RecommendationService"),
            ("adservice", "hipstershop.AdService"),
            ("checkoutservice", "hipstershop.CheckoutService"),
            ("shippingservice", "hipstershop.ShippingService"),
        ],
        "checkoutservice": [
            ("cartservice", "hipstershop.CartService"),
            ("productcatalogservice", "hipstershop.ProductCatalogService"),
            ("currencyservice", "hipstershop.CurrencyService"),
            ("shippingservice", "hipstershop.ShippingService"),
            ("paymentservice", "hipstershop.PaymentService"),
            ("emailservice", "hipstershop.EmailService"),
        ],
        "recommendationservice": [("productcatalogservice", "hipstershop.ProductCatalogService")],
    }
    self_grpc = {
        "cartservice": "hipstershop.CartService",
        "productcatalogservice": "hipstershop.ProductCatalogService",
        "currencyservice": "hipstershop.CurrencyService",
        "recommendationservice": "hipstershop.RecommendationService",
        "adservice": "hipstershop.AdService",
        "checkoutservice": "hipstershop.CheckoutService",
        "shippingservice": "hipstershop.ShippingService",
        "paymentservice": "hipstershop.PaymentService",
        "emailservice": "hipstershop.EmailService",
    }
    for name in boutique:
        base = DEMO / "boutique" / name
        readme(base / "README.md", f"Сервис {name} входит в локальную копию Online Boutique.")
        write(base / "daas-meta.json", json.dumps(META, ensure_ascii=False) + "\n")
        calls = []
        for _target, grpc_name in outgoing.get(name, []):
            calls.append(
                call(
                    "grpc",
                    "Call",
                    grpc_name,
                    f"Вызов {grpc_name}.",
                    grpc_name,
                    "medium",
                )
            )
        databases = []
        fingerprints = []
        if name == "cartservice":
            databases.append({"engine": "redis", "name": "redis", "description_ru": "Корзина."})
            calls.append(call("db", "query", "redis", "Хранит корзину.", "redis", "medium"))
            fingerprints.append({"kind": "db", "value": "redis"})
        if name in self_grpc:
            fingerprints.append({"kind": "grpc_service", "value": self_grpc[name]})
        dump(FIX / name / "integrations.json", integ(calls, databases, [], fingerprints))

    for i in range(1, 11):
        name = f"svc-{i:02d}"
        base = DEMO / "load" / name
        readme(base / "README.md", f"Сервис {name} нужен только для приёма коммитов.")
        write(base / "daas-meta.json", json.dumps(META, ensure_ascii=False) + "\n")
        dump(
            FIX / name / "integrations.json",
            integ([], [], [], [{"kind": "http_host", "value": f"{name}:8080"}]),
        )

    dump(
        FIX / "checkout" / "integrations.json",
        integ(
            [
                call(
                    "http",
                    "POST",
                    "http://inventory:8080/v1/reservations",
                    "Резервирует товар.",
                    "inventory:8080",
                    "high",
                    target_alias="inventory",
                    code_path="internal/client/inventory.go",
                ),
                call(
                    "grpc",
                    "Charge",
                    "billing.Billing/Charge",
                    "Списывает оплату.",
                    "billing.Billing",
                    "high",
                    target_alias="billing",
                    code_path="internal/client/billing.go",
                ),
                call("db", "query", "checkout", "Хранит заказ.", "checkout", "high", code_path="internal/store/db.go"),
            ],
            [{"engine": "postgresql", "name": "checkout", "description_ru": "Заказы."}],
            [],
            [
                {"kind": "http_host", "value": "checkout:8080"},
                {"kind": "db", "value": "checkout"},
            ],
        ),
    )
    dump(
        FIX / "inventory" / "integrations.json",
        integ(
            [
                call(
                    "broker",
                    "publish",
                    "stock.reserved",
                    "Публикует резерв товара.",
                    "stock.reserved",
                    "high",
                    role="producer",
                    broker_protocol="rabbitmq",
                    code_path="internal/bus/publish.go",
                ),
                call("db", "query", "inventory", "Хранит остатки.", "inventory", "high", code_path="internal/store/db.go"),
            ],
            [{"engine": "postgresql", "name": "inventory", "description_ru": "Остатки."}],
            [{"kind": "topic", "name": "stock.reserved", "description_ru": "Резерв товара."}],
            [
                {"kind": "http_host", "value": "inventory:8080"},
                {"kind": "db", "value": "inventory"},
            ],
        ),
    )
    dump(
        FIX / "billing" / "integrations.json",
        integ(
            [
                call(
                    "broker",
                    "consume",
                    "stock.reserved",
                    "Читает резерв товара.",
                    "stock.reserved",
                    "high",
                    role="consumer",
                    broker_protocol="rabbitmq",
                    code_path="internal/bus/consume.go",
                ),
                call(
                    "http",
                    "POST",
                    "http://fraud-detector.internal:8080/v1/check",
                    "Проверяет платёж.",
                    "fraud-detector.internal:8080",
                    "low",
                    code_path="internal/client/fraud.go",
                ),
            ],
            [],
            [{"kind": "topic", "name": "stock.reserved", "description_ru": "Резерв товара."}],
            [{"kind": "grpc_service", "value": "billing.Billing"}],
        ),
    )
    dump(
        FIX / "fraud-detector" / "integrations.json",
        integ(
            [],
            [],
            [],
            [{"kind": "http_host", "value": "fraud-detector.internal:8080"}],
        ),
    )

    doc = {
        "sections": [
            {
                "slug": "overview",
                "title": "Обзор",
                "parent_slug": None,
                "position": 0,
                "body_md": "Сервис ведёт свою работу и хранит данные в своей базе. Текст написан по русски.",
                "source_refs": [{"path": "README.md", "start_line": 1, "end_line": 12}],
            }
        ]
    }
    dump(FIX / "documentation.json", doc)
    checkout_doc = json.loads(json.dumps(doc))
    checkout_doc["sections"][0]["body_md"] = "Сервис checkout принимает заказ и резервирует товар в inventory."
    dump(FIX / "checkout" / "documentation.json", checkout_doc)

    dump(
        FIX / "chunks.json",
        {
            "doc_chunks": [{"section_slug": "overview", "start_char": 0, "end_char": 40}],
            "code_chunks": [{"path": "README.md", "start_line": 1, "end_line": 12}],
        },
    )
    dump(
        FIX / "project_map.json",
        {
            "name": "service",
            "description_ru": "Сервис из демо стенда.",
            "languages": ["go"],
            "stack": [{"name": "go", "version": "1.23"}],
            "entrypoints": ["README.md"],
            "unparsed_files": [],
        },
    )
    dump(
        FIX / "modules.json",
        {"modules": [{"name": "root", "path": "README.md", "summary_ru": "Корень сервиса.", "depends_on": []}]},
    )
    dump(
        FIX / "api.json",
        {
            "operations": [
                {
                    "kind": "http",
                    "method": "GET",
                    "path_or_name": "/healthz",
                    "summary_ru": "Проверка живости.",
                    "code_path": "README.md",
                    "code_start": 1,
                    "code_end": 12,
                }
            ],
            "contracts": [],
        },
    )
    dump(
        FIX / "triage.json",
        {"class": "cosmetic", "reason_ru": "Правка не меняет поведение.", "affected_sections": []},
    )
    dump(
        FIX / "checkout" / "triage.json",
        {"class": "local", "reason_ru": "Меняется обзор сервиса.", "affected_sections": ["overview"]},
    )
    dump(
        FIX / "minimal_edit.json",
        {
            "sections": [
                {
                    "slug": "overview",
                    "title": "Обзор",
                    "body_md": "Сервис ведёт свою работу и хранит данные в своей базе.",
                    "source_refs": [{"path": "README.md", "start_line": 1, "end_line": 12}],
                }
            ]
        },
    )
    dump(
        FIX / "checkout" / "minimal_edit.json",
        {
            "sections": [
                {
                    "slug": "overview",
                    "title": "Обзор",
                    "body_md": "Сервис checkout обновляет обзор заказа после правки описания.",
                    "source_refs": [{"path": "README.md", "start_line": 1, "end_line": 12}],
                }
            ]
        },
    )
    dump(FIX / "integrations.json", integ([], [], [], []))
    print("demo trees and fixtures written")


def dump(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    path.chmod(0o644)


if __name__ == "__main__":
    main()
