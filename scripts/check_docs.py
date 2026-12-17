#!/usr/bin/env python3
"""Проверки комплекта спеки: тире, маркеры незавершённости, секреты, ссылки, Mermaid, JSON Schema, .env."""

from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", ".venv"}
TEXT_SUFFIXES = {".md", ".yaml", ".yml", ".sql", ".json", ".py", ".example", ".txt"}
ZERO_ENCRYPTION_KEY = base64.b64encode(bytes(32)).decode("ascii")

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


def iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix in TEXT_SUFFIXES or path.name in {".env.example", ".gitignore"}:
            files.append(path)
    return files


def check_text(path: Path, errors: list[str], root: Path) -> None:
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(root)
    for line_no, line in enumerate(text.splitlines(), 1):
        for char, name in FORBIDDEN_CHARS.items():
            if char in line:
                errors.append(f"{rel}:{line_no}: символ {name}")
        if any(marker in line for marker in _MARKERS):
            errors.append(f"{rel}:{line_no}: запрещённый маркер")
        if SECRET_RE.search(line):
            errors.append(f"{rel}:{line_no}: похоже на секрет")
    if path.suffix == ".md":
        check_links(path, text, errors, root)
        check_mermaid(path, text, errors, root)


def check_links(path: Path, text: str, errors: list[str], root: Path) -> None:
    rel = path.relative_to(root)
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


def check_mermaid(path: Path, text: str, errors: list[str], root: Path) -> None:
    blocks = MERMAID_RE.findall(text)
    if not blocks:
        return
    rel = path.relative_to(root)
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", node_mermaid_program()],
        input=json.dumps(blocks),
        text=True,
        capture_output=True,
        cwd=root,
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


def repo_files(root: Path) -> list[Path]:
    """Файлы, которые попадут в git. Локальный .env из gitignore не учитывается."""
    if (root / ".git").exists():
        proc = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            capture_output=True,
            check=True,
        )
        files: list[Path] = []
        for rel in proc.stdout.decode("utf-8").split("\0"):
            if not rel:
                continue
            path = root / rel
            if path.is_file():
                files.append(path)
        return files
    files = []
    for path in root.rglob("*"):
        if path.is_file() and not any(part in SKIP_DIRS for part in path.parts):
            files.append(path)
    return files


def secret_slot(name: str) -> str | None:
    if name == "DAAS_TOKEN_ENCRYPTION_KEY":
        return "encryption-key"
    if name.endswith(("_API_KEY", "_TOKEN", "_SECRET", "_ENCRYPTION_KEY_PREVIOUS")):
        return "empty"
    if name.endswith(("_PASSWORD", "_PASS")):
        return "change-me"
    return None


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
        return value[1:-1]
    return value


def url_password(value: str) -> str | None:
    matched = re.match(r"^[a-z][a-z0-9+.-]*://([^/\s?#]+)", value, re.IGNORECASE)
    if not matched or "@" not in matched.group(1):
        return None
    userinfo, _host = matched.group(1).rsplit("@", 1)
    if ":" not in userinfo:
        return None
    return userinfo.split(":", 1)[1]


def check_env(errors: list[str], root: Path) -> None:
    """AC-INFRA-004: в дереве нет .env, кроме корневого .env.example с плейсхолдерами."""
    for path in repo_files(root):
        if path.name != ".env" and not path.name.startswith(".env."):
            continue
        if path.name == ".env.example" and path.parent == root:
            continue
        errors.append(f"{path.relative_to(root)}: файл .env запрещён, допустим только .env.example")
    example = root / ".env.example"
    if not example.is_file():
        errors.append(".env.example: нет файла")
        return
    values: dict[str, str] = {}
    try:
        lines = example.read_text(encoding="utf-8").splitlines()
    except UnicodeDecodeError:
        errors.append(".env.example: не utf-8")
        return
    for line_no, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        body = stripped[len("export ") :] if stripped.startswith("export ") else stripped
        if "=" not in body:
            errors.append(f".env.example:{line_no}: строка без ключа")
            continue
        name, raw_value = body.split("=", 1)
        name = name.strip()
        value = unquote(raw_value.strip())
        values[name] = value
        if SECRET_RE.search(value):
            errors.append(f".env.example:{line_no}: похоже на секрет")
        slot = secret_slot(name)
        if slot == "empty" and value != "":
            errors.append(f".env.example:{line_no}: {name} должно быть пустым")
        elif slot == "change-me" and value != "change-me":
            errors.append(f".env.example:{line_no}: {name} должно быть change-me")
        elif slot == "encryption-key" and value not in {"", ZERO_ENCRYPTION_KEY}:
            errors.append(
                f".env.example:{line_no}: {name} должно быть пустым или публичным примером из 32 нулевых байт"
            )
        password = url_password(value)
        if password is not None and password != "change-me":
            errors.append(f".env.example:{line_no}: пароль в URL должен быть change-me")
    if "DAAS_LLM_API_KEY" not in values:
        errors.append(".env.example: нет пустого поля ключа DAAS_LLM_API_KEY")
    if "POSTGRES_PASSWORD" not in values:
        errors.append(".env.example: нет плейсхолдера change-me")


def check_schemas(errors: list[str], root: Path) -> None:
    try:
        from jsonschema import Draft202012Validator
        from jsonschema.exceptions import SchemaError, ValidationError
    except ImportError:
        errors.append("jsonschema не установлен")
        return
    contracts = root / "docs" / "contracts"
    if not contracts.is_dir():
        return
    llm = contracts / "llm"
    for schema_path in sorted(contracts.rglob("*.schema.json")):
        rel = schema_path.relative_to(root)
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: не JSON: {exc.msg}")
            continue
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            errors.append(f"{rel}: схема не Draft 2020-12: {exc.message}")
            continue
        if schema_path.parent != llm:
            continue
        name = schema_path.name.replace(".schema.json", "")
        example_path = llm / "examples" / f"{name}.json"
        if not example_path.exists():
            errors.append(f"нет примера для {name}")
            continue
        try:
            example = json.loads(example_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{example_path.relative_to(root)}: не JSON: {exc.msg}")
            continue
        try:
            Draft202012Validator(schema).validate(example)
        except ValidationError as exc:
            errors.append(f"{example_path.relative_to(root)}: {exc.message}")


def collect_errors(root: Path) -> list[str]:
    errors: list[str] = []
    for path in iter_files(root):
        if path.name == "check_docs.py":
            continue
        try:
            check_text(path, errors, root)
        except UnicodeDecodeError:
            errors.append(f"{path}: не utf-8")
    check_schemas(errors, root)
    check_env(errors, root)
    return errors


def main() -> int:
    root = ROOT
    if len(sys.argv) == 3 and sys.argv[1] == "--root":
        root = Path(sys.argv[2]).resolve()
    elif len(sys.argv) != 1:
        print("использование: check_docs.py [--root DIR]", file=sys.stderr)
        return 2
    errors = collect_errors(root)
    if errors:
        print("\n".join(errors))
        return 1
    print("check_docs: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
