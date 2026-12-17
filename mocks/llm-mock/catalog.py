"""Выбор фикстуры: скрипт, sequence, файл ключа, общий файл."""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from mockscript import ALLOWED_ERRORS, ScriptItem, ScriptQueue

Kind = Literal["json", "error", "invalid_json", "schema_fail", "missing", "internal"]


@dataclass(frozen=True)
class Decision:
    kind: Kind
    payload: dict[str, Any] | None = None
    error: str | None = None


def decision_from_error_name(name: str) -> Decision:
    if name == "invalid_json":
        return Decision("invalid_json", error=name)
    if name == "schema_fail":
        return Decision("schema_fail", error=name)
    if name in ALLOWED_ERRORS:
        return Decision("error", error=name)
    return Decision("internal")


class Catalog:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.script = ScriptQueue()
        self.cursors: dict[str, int] = {}
        self._lock = threading.Lock()

    def replace_script(self, items: list[ScriptItem]) -> None:
        with self._lock:
            self.script.replace(items)

    def clear_script(self) -> None:
        with self._lock:
            self.script.clear()

    def script_items(self) -> list[dict[str, str]]:
        with self._lock:
            return self.script.remaining()

    def resolve_chat(
        self, role: str, schema_name: str, key: str, header_error: str | None
    ) -> Decision:
        with self._lock:
            return self._resolve_chat(role, schema_name, key, header_error)

    def _resolve_chat(
        self, role: str, schema_name: str, key: str, header_error: str | None
    ) -> Decision:
        if header_error:
            return decision_from_error_name(header_error)
        item = self.script.pop_match(role, schema_name, key)
        if item is not None:
            return self._from_script_item(item)
        sequenced = self._sequence_decision(role, schema_name, key)
        if sequenced is not None:
            return sequenced
        return self._load_static(key, schema_name)

    def _from_script_item(self, item: ScriptItem) -> Decision:
        if item.error is not None:
            return decision_from_error_name(item.error)
        if item.fixture is None:
            return Decision("internal")
        return self._named_fixture(item.fixture)

    def _sequence_decision(self, role: str, schema_name: str, key: str) -> Decision | None:
        path = self._sequence_file(key, schema_name)
        if path is None:
            return None
        parsed = self._read_json(path)
        if isinstance(parsed, Decision):
            return parsed
        if not isinstance(parsed, list):
            return Decision("internal")
        static = self._static_file(key, schema_name)
        pool: list[dict[str, Any]] = []
        for element in parsed:
            if not isinstance(element, dict):
                return Decision("internal")
            element_role = element.get("model_role")
            if element_role is not None and not isinstance(element_role, str):
                return Decision("internal")
            if isinstance(element_role, str) and element_role != role:
                continue
            if element_role is None and static is not None:
                continue
            pool.append(element)
        if not pool:
            return None
        cursor_id = f"{path}:{role}"
        index = self.cursors.get(cursor_id, 0)
        if index >= len(pool):
            picked = pool[-1]
        else:
            picked = pool[index]
            self.cursors[cursor_id] = index + 1
        return self._from_element(picked)

    def _from_element(self, element: dict[str, Any]) -> Decision:
        if "error" in element:
            error = element["error"]
            if not isinstance(error, str):
                return Decision("internal")
            return decision_from_error_name(error)
        if "fixture" in element:
            name = element["fixture"]
            if not isinstance(name, str):
                return Decision("internal")
            return self._named_fixture(name)
        body: dict[str, Any] = {}
        for key, value in element.items():
            if key == "model_role":
                continue
            if not isinstance(key, str):
                return Decision("internal")
            body[key] = value
        return Decision("json", payload=body)

    def _named_fixture(self, name: str) -> Decision:
        path = self.root / f"{name}.json"
        if not self._inside(path) or not path.is_file():
            if path.exists() and not self._inside(path):
                return Decision("internal")
            return Decision("missing")
        return self._read_object(path)

    def _load_static(self, key: str, schema_name: str) -> Decision:
        path = self._static_file(key, schema_name)
        if path is None:
            return Decision("missing")
        return self._read_object(path)

    def _static_file(self, key: str, schema_name: str) -> Path | None:
        if key:
            specific = self.root / key / f"{schema_name}.json"
            if specific.is_file() and self._inside(specific):
                return specific
        generic = self.root / f"{schema_name}.json"
        if generic.is_file() and self._inside(generic):
            return generic
        return None

    def _sequence_file(self, key: str, schema_name: str) -> Path | None:
        if key:
            specific = self.root / key / f"{schema_name}.sequence.json"
            if specific.is_file() and self._inside(specific):
                return specific
        generic = self.root / f"{schema_name}.sequence.json"
        if generic.is_file() and self._inside(generic):
            return generic
        return None

    def _read_object(self, path: Path) -> Decision:
        parsed = self._read_json(path)
        if isinstance(parsed, Decision):
            return parsed
        if not isinstance(parsed, dict):
            return Decision("internal")
        payload: dict[str, Any] = {}
        for key, value in parsed.items():
            if not isinstance(key, str):
                return Decision("internal")
            payload[key] = value
        return Decision("json", payload=payload)

    def _read_json(self, path: Path) -> Decision | dict[str, Any] | list[Any]:
        if not self._inside(path):
            return Decision("internal")
        try:
            data: object = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            return Decision("internal")
        if isinstance(data, dict):
            payload: dict[str, Any] = {}
            for key, value in data.items():
                if not isinstance(key, str):
                    return Decision("internal")
                payload[key] = value
            return payload
        if isinstance(data, list):
            return data
        return Decision("internal")

    def _inside(self, path: Path) -> bool:
        try:
            resolved = path.resolve()
        except OSError:
            return False
        return resolved.is_relative_to(self.root)
