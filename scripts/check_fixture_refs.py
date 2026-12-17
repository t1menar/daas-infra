#!/usr/bin/env python3
"""Проверяет, что пути фикстур мока есть в demo-services и JSON проходит схему."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "mocks" / "llm-mock" / "fixtures"
SCHEMA_DIR = ROOT / "docs" / "contracts" / "llm"

KEY_DIR = {
    "checkout": "demo-services/a-checkout",
    "inventory": "demo-services/b-inventory",
    "billing": "demo-services/c-billing",
    "fraud-detector": "demo-services/fraud-detector",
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


def refs(schema: str, doc: dict) -> list[tuple[str, int]]:
    found: list[tuple[str, int]] = []
    if schema in {"documentation", "minimal_edit"}:
        for section in doc.get("sections", []):
            for ref in section.get("source_refs", []):
                found.append((ref["path"], int(ref["end_line"])))
    elif schema == "chunks":
        for chunk in doc.get("code_chunks", []):
            found.append((chunk["path"], int(chunk["end_line"])))
    elif schema == "integrations":
        for item in doc.get("integrations", []):
            if item.get("code_path"):
                found.append((item["code_path"], int(item.get("code_end") or 1)))
    elif schema == "api":
        for op in doc.get("operations", []):
            if op.get("code_path"):
                found.append((op["code_path"], int(op.get("code_end") or 1)))
    elif schema == "project_map":
        for entry in doc.get("entrypoints", []):
            found.append((entry, 1))
    elif schema == "modules":
        for module in doc.get("modules", []):
            if module.get("path"):
                found.append((module["path"], 1))
    return found


def load_schema(name: str) -> dict:
    return json.loads((SCHEMA_DIR / f"{name}.schema.json").read_text(encoding="utf-8"))


def main() -> int:
    errors: list[str] = []
    schemas = {name: load_schema(name) for name in SCHEMAS}
    for key, rel in KEY_DIR.items():
        base = ROOT / rel
        if not base.is_dir():
            errors.append(f"{rel}: каталога нет")
            continue
        for schema in SCHEMAS:
            specific = FIX / key / f"{schema}.json"
            shared = FIX / f"{schema}.json"
            path = specific if specific.exists() else shared
            if not path.exists():
                continue
            doc = json.loads(path.read_text(encoding="utf-8"))
            try:
                jsonschema.validate(doc, schemas[schema])
            except jsonschema.ValidationError as exc:
                errors.append(f"{path.relative_to(ROOT)}: {exc.message}")
                continue
            for rel_path, end_line in refs(schema, doc):
                target = base / rel_path
                if not target.is_file():
                    errors.append(f"{key} {schema}: нет файла {rel}/{rel_path}")
                    continue
                lines = target.read_text(encoding="utf-8").splitlines()
                if end_line > len(lines):
                    errors.append(
                        f"{key} {schema}: {rel_path} end_line {end_line} больше {len(lines)} строк"
                    )
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"fixture refs ok, keys {len(KEY_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
