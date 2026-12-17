#!/usr/bin/env python3
"""Проверяет, что пути фикстур мока есть в demo-services и JSON проходит схему.

Скрипт не учитывает service_alias, тенанты и второй шаг ResolveJob.
Эти случаи покрываются AC-CORE-065, AC-CORE-066 и AC-CORE-067.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError

ROOT = Path(__file__).resolve().parents[1]

KEY_DIR = {
    "checkout": "demo-services/a-checkout",
    "inventory": "demo-services/b-inventory",
    "billing": "demo-services/c-billing",
    "fraud-detector": "demo-services/fraud-detector",
    "svc-schema-fail": "demo-services/a-checkout",
}
for name in (
    "frontend",
    "checkoutservice",
    "recommendationservice",
    "cartservice",
    "productcatalogservice",
    "currencyservice",
    "paymentservice",
    "shippingservice",
    "emailservice",
    "adservice",
):
    KEY_DIR[name] = f"demo-services/boutique/{name}"
for i in range(1, 11):
    key = f"svc-{i:02d}"
    KEY_DIR[key] = f"demo-services/load/{key}"

SCHEMAS = (
    "integrations",
    "documentation",
    "chunks",
    "project_map",
    "modules",
    "api",
    "triage",
    "minimal_edit",
)


def spans(schema: str, doc: dict) -> list[tuple[str, int | None, int | None]]:
    found: list[tuple[str, int | None, int | None]] = []
    if schema in {"documentation", "minimal_edit"}:
        for section in doc.get("sections", []):
            for ref in section.get("source_refs", []):
                found.append((ref["path"], ref.get("start_line"), ref.get("end_line")))
    elif schema == "chunks":
        for chunk in doc.get("code_chunks", []):
            found.append((chunk["path"], chunk.get("start_line"), chunk.get("end_line")))
    elif schema == "integrations":
        for item in doc.get("integrations", []):
            if item.get("code_path"):
                found.append((item["code_path"], item.get("code_start"), item.get("code_end")))
    elif schema == "api":
        for op in doc.get("operations", []):
            if op.get("code_path"):
                found.append((op["code_path"], op.get("code_start"), op.get("code_end")))
    elif schema == "project_map":
        for entry in doc.get("entrypoints", []):
            found.append((entry, 1, 1))
    elif schema == "modules":
        for module in doc.get("modules", []):
            if module.get("path"):
                found.append((module["path"], 1, 1))
    return found


def load_integrations(key: str, root: Path = ROOT) -> dict:
    fix = root / "mocks" / "llm-mock" / "fixtures"
    specific = fix / key / "integrations.json"
    path = specific if specific.exists() else fix / "integrations.json"
    return json.loads(path.read_text(encoding="utf-8"))


def expected_edges(docs: dict[str, dict]) -> set[tuple[str, str, str]]:
    fingerprints = {
        name: {(item["kind"], item["value"]) for item in doc.get("fingerprints", [])}
        for name, doc in docs.items()
    }
    edges: set[tuple[str, str, str]] = set()
    for source, doc in docs.items():
        for item in doc.get("integrations", []):
            kind = item.get("kind")
            if kind in {"http", "grpc"}:
                alias = item.get("target_alias") or ""
                if alias:
                    hits = [name for name in docs if name == alias and name != source]
                else:
                    fp_kind = "http_host" if kind == "http" else "grpc_service"
                    needle = (fp_kind, item.get("fingerprint"))
                    hits = [
                        name
                        for name, fps in fingerprints.items()
                        if name != source and needle in fps
                    ]
                if len(hits) == 1:
                    edges.add((source, hits[0], kind))
            elif kind == "broker" and item.get("role") == "producer":
                topic = item.get("fingerprint")
                proto = item.get("broker_protocol")
                hits = []
                for name, other in docs.items():
                    if name == source:
                        continue
                    for row in other.get("integrations", []):
                        if (
                            row.get("kind") == "broker"
                            and row.get("role") == "consumer"
                            and row.get("fingerprint") == topic
                            and row.get("broker_protocol") == proto
                        ):
                            hits.append(name)
                for name in hits:
                    edges.add((source, name, "broker"))
    return edges


def check_graph(errors: list[str], root: Path = ROOT, key_dir: dict[str, str] | None = None) -> None:
    keys = KEY_DIR if key_dir is None else key_dir
    docs = {key: load_integrations(key, root) for key in keys}
    edges = expected_edges(docs)
    required = {
        ("checkout", "inventory", "http"),
        ("checkout", "billing", "grpc"),
        ("inventory", "billing", "broker"),
        ("frontend", "cartservice", "grpc"),
        ("frontend", "productcatalogservice", "grpc"),
        ("frontend", "currencyservice", "grpc"),
        ("frontend", "recommendationservice", "grpc"),
        ("frontend", "adservice", "grpc"),
        ("frontend", "checkoutservice", "grpc"),
        ("frontend", "shippingservice", "grpc"),
        ("checkoutservice", "cartservice", "grpc"),
        ("checkoutservice", "productcatalogservice", "grpc"),
        ("checkoutservice", "currencyservice", "grpc"),
        ("checkoutservice", "shippingservice", "grpc"),
        ("checkoutservice", "paymentservice", "grpc"),
        ("checkoutservice", "emailservice", "grpc"),
        ("recommendationservice", "productcatalogservice", "grpc"),
    }
    missing = sorted(required - edges)
    if missing:
        errors.append("ребра фикстур не сходятся с AC-E2E-001 и AC-E2E-006: " + ", ".join(map(str, missing)))
    databases = {item.get("name") for item in docs["cartservice"].get("databases", [])}
    if "redis" not in databases:
        errors.append("cartservice: нет database redis")
    billing_db = {item.get("name") for item in docs["billing"].get("databases", [])}
    if "billing_db" not in billing_db:
        errors.append("billing: нет database billing_db")


def collect_errors(
    root: Path | None = None,
    key_dir: dict[str, str] | None = None,
    schema_names: tuple[str, ...] | None = None,
    *,
    with_graph: bool = True,
) -> list[str]:
    root = root or ROOT
    keys = KEY_DIR if key_dir is None else key_dir
    names = SCHEMAS if schema_names is None else schema_names
    fix = root / "mocks" / "llm-mock" / "fixtures"
    errors: list[str] = []
    if not fix.is_dir():
        errors.append("нет каталога фикстур mocks/llm-mock/fixtures")
        return errors
    for child in fix.iterdir():
        if child.is_dir() and child.name not in keys:
            errors.append(f"лишний каталог фикстур {child.name}, его нет в KEY_DIR")
    validators: dict[str, Draft202012Validator] = {}
    for name in names:
        schema_path = root / "docs" / "contracts" / "llm" / f"{name}.schema.json"
        if not schema_path.is_file():
            errors.append(f"нет схемы {name}")
            continue
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            errors.append(f"{schema_path.relative_to(root)}: схема не Draft 2020-12: {exc.message}")
            continue
        validators[name] = Draft202012Validator(schema)
    for key, rel in keys.items():
        base = root / rel
        if not base.is_dir():
            errors.append(f"{rel}: каталога нет")
            continue
        for schema in names:
            validator = validators.get(schema)
            if validator is None:
                continue
            specific = fix / key / f"{schema}.json"
            shared = fix / f"{schema}.json"
            path = specific if specific.exists() else shared
            if not path.exists():
                continue
            doc = json.loads(path.read_text(encoding="utf-8"))
            try:
                validator.validate(doc)
            except ValidationError as exc:
                errors.append(f"{path.relative_to(root)}: {exc.message}")
                continue
            for rel_path, start_line, end_line in spans(schema, doc):
                if start_line is None or end_line is None:
                    errors.append(f"{key} {schema}: у {rel_path} нет start_line и end_line")
                    continue
                if int(start_line) > int(end_line):
                    errors.append(
                        f"{key} {schema}: {rel_path} start_line {start_line} больше end_line {end_line}"
                    )
                    continue
                target = base / rel_path
                if not target.is_file():
                    errors.append(f"{key} {schema}: нет файла {rel}/{rel_path}")
                    continue
                lines = target.read_text(encoding="utf-8").splitlines()
                if int(end_line) > len(lines):
                    errors.append(
                        f"{key} {schema}: {rel_path} end_line {end_line} больше {len(lines)} строк"
                    )
    if with_graph:
        check_graph(errors, root, keys)
    return errors


def main() -> int:
    errors = collect_errors()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"fixture refs ok, keys {len(KEY_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
