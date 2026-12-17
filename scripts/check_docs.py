#!/usr/bin/env python3
"""Проверки комплекта спеки: тире, маркеры незавершённости, секреты, ссылки, Mermaid, JSON Schema."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", ".venv"}
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".sql", ".json", ".py", ".example", ".txt"}

FORBIDDEN_CHARS = {"\u2014": "emdash", "\u2013": "endash"}
_MARKERS = ("TB" + "D", "TO" + "DO", "FIX" + "ME", "уточнить позже")
SECRET_RE = re.compile(
    "AKIA[0-9A-Z]{16}|github_pat_[A-Za-z0-9_]+|"
    + "gl" + "pat-[A-Za-z0-9\\-]+|"
    + "sk-[A-Za-z0-9]{16,}|"
    + "xox[baprs]-[A-Za-z0-9\\-]+|"
    + "-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
MERMAID_RE = re.compile(r"```mermaid\n(.*?)```", re.S)


def iter_files() -> list[Path]:
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix in TEXT_SUFFIXES or path.name in {".env.example", ".gitignore"}:
            files.append(path)
    return files


def check_text(path: Path, errors: list[str]) -> None:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT)
    for line_no, line in enumerate(text.splitlines(), 1):
        for char, name in FORBIDDEN_CHARS.items():
            if char in line:
                errors.append(f"{rel}:{line_no}: символ {name}")
        if any(marker in line for marker in _MARKERS):
            errors.append(f"{rel}:{line_no}: запрещённый маркер")
        if SECRET_RE.search(line):
            errors.append(f"{rel}:{line_no}: похоже на секрет")
    if path.suffix == ".md":
        check_links(path, text, errors)
        check_mermaid(path, text, errors)


def check_links(path: Path, text: str, errors: list[str]) -> None:
    rel = path.relative_to(ROOT)
    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if target.startswith("#"):
            continue
        path_part, _, _anchor = target.partition("#")
        if not path_part:
            continue
        resolved = (path.parent / path_part).resolve()
        if not resolved.exists():
            errors.append(f"{rel}: битая ссылка {target}")


def check_mermaid(path: Path, text: str, errors: list[str]) -> None:
    blocks = MERMAID_RE.findall(text)
    if not blocks:
        return
    rel = path.relative_to(ROOT)
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", node_mermaid_program()],
        input=json.dumps(blocks),
        text=True,
        capture_output=True,
        cwd=ROOT,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "mermaid").strip().splitlines()
        errors.append(f"{rel}: mermaid {detail[-1] if detail else 'ошибка'}")


def node_mermaid_program() -> str:
    return """
import { JSDOM } from "jsdom";
const dom = new JSDOM("<!DOCTYPE html><html><body></body></html>");
globalThis.window = dom.window;
globalThis.document = dom.window.document;
globalThis.DOMParser = dom.window.DOMParser;
globalThis.HTMLElement = dom.window.HTMLElement;
globalThis.SVGElement = dom.window.SVGElement;
const { default: mermaid } = await import("mermaid");
const blocks = JSON.parse(await new Promise((resolve) => {
  let data = "";
  process.stdin.setEncoding("utf8");
  process.stdin.on("data", (chunk) => { data += chunk; });
  process.stdin.on("end", () => resolve(data));
}));
for (let i = 0; i < blocks.length; i++) {
  try {
    await mermaid.parse(blocks[i]);
  } catch (err) {
    const msg = (err && err.message) || String(err);
    console.error("block " + i + ": " + msg.split("\\n")[0]);
    process.exit(1);
  }
}
"""


def check_schemas(errors: list[str]) -> None:
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        errors.append("jsonschema не установлен")
        return
    root = ROOT / "docs" / "contracts" / "llm"
    for schema_path in sorted(root.glob("*.schema.json")):
        name = schema_path.name.replace(".schema.json", "")
        example_path = root / "examples" / f"{name}.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        if not example_path.exists():
            errors.append(f"нет примера для {name}")
            continue
        example = json.loads(example_path.read_text(encoding="utf-8"))
        Draft202012Validator(schema).validate(example)


def main() -> int:
    errors: list[str] = []
    for path in iter_files():
        if path.suffix == ".py" and "check_docs.py" in path.name:
            continue
        try:
            check_text(path, errors)
        except UnicodeDecodeError:
            errors.append(f"{path}: не utf-8")
    check_schemas(errors)
    if errors:
        print("\n".join(errors))
        return 1
    print("check_docs: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
