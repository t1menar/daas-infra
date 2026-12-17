"""Очередь POST /__mock/script."""

from __future__ import annotations

from dataclasses import dataclass

ALLOWED_ERRORS = frozenset({"401", "403", "429", "500", "timeout", "invalid_json", "schema_fail"})
ALLOWED_ROLES = frozenset({"ANALYSIS", "FAST", "EMBEDDING", "FALLBACK"})
NAME_PATTERN = r"[A-Za-z0-9_-]+"
ITEM_FIELDS = frozenset({"model_role", "schema", "key", "error", "fixture"})


@dataclass(frozen=True)
class ScriptItem:
    model_role: str | None
    schema_name: str | None
    key: str | None
    error: str | None
    fixture: str | None

    def matches(self, role: str, schema_name: str, key: str) -> bool:
        if self.model_role is not None and self.model_role != role:
            return False
        if self.schema_name is not None and self.schema_name != schema_name:
            return False
        if self.key is not None and self.key != key:
            return False
        return True

    def public(self) -> dict[str, str]:
        out: dict[str, str] = {}
        if self.model_role is not None:
            out["model_role"] = self.model_role
        if self.schema_name is not None:
            out["schema"] = self.schema_name
        if self.key is not None:
            out["key"] = self.key
        if self.error is not None:
            out["error"] = self.error
        if self.fixture is not None:
            out["fixture"] = self.fixture
        return out


class ScriptProblem(Exception):
    def __init__(self, field: str, message: str) -> None:
        self.field = field
        self.message = message
        super().__init__(message)


class ScriptQueue:
    def __init__(self) -> None:
        self._items: list[ScriptItem] = []

    def replace(self, items: list[ScriptItem]) -> None:
        self._items = list(items)

    def clear(self) -> None:
        self._items.clear()

    def remaining(self) -> list[dict[str, str]]:
        return [item.public() for item in self._items]

    def pop_match(self, role: str, schema_name: str, key: str) -> ScriptItem | None:
        for index, item in enumerate(self._items):
            if item.matches(role, schema_name, key):
                return self._items.pop(index)
        return None


def _optional_name(item: dict[str, object], field: str, label: str) -> str | None:
    if field not in item:
        return None
    value = item[field]
    if not isinstance(value, str) or not value or not _is_name(value):
        raise ScriptProblem(field, label)
    return value


def _is_name(value: str) -> bool:
    if ".." in value:
        return False
    for char in value:
        ok = ("A" <= char <= "Z") or ("a" <= char <= "z") or char.isdigit() or char in {"_", "-"}
        if not ok:
            return False
    return True


def parse_script(body: object) -> list[ScriptItem]:
    if not isinstance(body, dict):
        raise ScriptProblem("items", "Тело скрипта должно быть объектом")
    extra = set(body) - {"items"}
    if extra:
        raise ScriptProblem("items", "Недопустимое поле скрипта")
    raw_items = body.get("items")
    if not isinstance(raw_items, list):
        raise ScriptProblem("items", "Нет поля items")
    items: list[ScriptItem] = []
    for raw in raw_items:
        if not isinstance(raw, dict):
            raise ScriptProblem("items", "Элемент скрипта должен быть объектом")
        unknown = set(raw) - ITEM_FIELDS
        if unknown:
            raise ScriptProblem("items", "Недопустимое поле элемента скрипта")
        role = raw.get("model_role")
        if role is not None and role not in ALLOWED_ROLES:
            raise ScriptProblem("model_role", "Недопустимая роль")
        schema_name = _optional_name(raw, "schema", "Недопустимое имя схемы")
        key = _optional_name(raw, "key", "Недопустимый ключ фикстуры")
        fixture = _optional_name(raw, "fixture", "Недопустимое имя фикстуры")
        error = raw.get("error")
        if error is not None and error not in ALLOWED_ERRORS:
            raise ScriptProblem("error", "Недопустимый режим ошибки")
        if (error is None) == (fixture is None):
            raise ScriptProblem("items", "Нужен ровно один из error и fixture")
        if role is not None and not isinstance(role, str):
            raise ScriptProblem("model_role", "Недопустимая роль")
        if error is not None and not isinstance(error, str):
            raise ScriptProblem("error", "Недопустимый режим ошибки")
        items.append(
            ScriptItem(
                model_role=role if isinstance(role, str) else None,
                schema_name=schema_name,
                key=key,
                error=error if isinstance(error, str) else None,
                fixture=fixture,
            )
        )
    return items
