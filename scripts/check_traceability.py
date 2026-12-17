#!/usr/bin/env python3
"""Сверяет матрицу docs/testing/traceability.yaml с AC тега spec-v1.1.

Падает, если идентификатор есть только в приёмке или только в матрице,
если текст docs/acceptance разошёлся с тегом, если задача бэклога не совпала
со строкой, или если traceability.md разошёлся с yaml.
Если тега spec-v1.1 нет, приёмка читается из рабочего дерева и печатается
предупреждение. Если тег есть, а spec_commit в матрице нет, это тоже
предупреждение, и приёмка сверяется с тегом. Несовпадение заданного spec_commit
с тегом - ошибка. AC-CIRUNNER-012 без строки в backlog.yaml - предупреждение.
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TAG = "spec-v1.1"
EXPECTED_TOTAL = 208
# Убрать, когда Разработчик добавит AC-CIRUNNER-012 в T-CI-000 в backlog.yaml.
BACKLOG_DEFERRED = {"AC-CIRUNNER-012"}
YAML_PATH = ROOT / "docs" / "testing" / "traceability.yaml"
MD_PATH = ROOT / "docs" / "testing" / "traceability.md"
BACKLOG_PATH = ROOT / "docs" / "backlog.yaml"

MODULES = ("CORE", "ANALYZER", "FRONTEND", "CIRUNNER", "MCP", "INFRA", "E2E")
LEVELS = ("contract", "integration", "e2e-api", "e2e-ui", "load", "docs-quality")
LLM_MODES = ("none", "mock", "bridge", "real")
HARNESSES = ("static", "testcontainers", "process", "compose", "k6")
STATUSES = ("planned", "ready", "passed", "failed", "blocked", "skipped")
EXPECTED_COUNTS = {
    "CORE": 67,
    "ANALYZER": 50,
    "FRONTEND": 34,
    "CIRUNNER": 12,
    "MCP": 11,
    "INFRA": 20,
    "E2E": 14,
}
LEVEL_PREFIX = {
    "contract": "tests/contract/",
    "integration": "tests/integration/",
    "e2e-api": "tests/e2e/api/",
    "e2e-ui": "tests/e2e/ui/",
    "load": "tests/load/",
    "docs-quality": "tests/docs-quality/",
}
HARNESS_BY_LEVEL = {
    "contract": {"static"},
    "integration": {"testcontainers", "process", "compose"},
    "e2e-api": {"compose"},
    "e2e-ui": {"compose", "process"},
    "load": {"k6", "compose"},
    "docs-quality": {"compose"},
}
CANONICAL_ISSUES = set(range(3, 79))
# Заголовок ### AC-... считается критерием. Строка без ###, в том числе «изъят», в число AC не входит.
AC_RE = re.compile(r"^### (AC-(?:CORE|ANALYZER|FRONTEND|CIRUNNER|MCP|INFRA|E2E)-(\d{3}))\s*$")
ROW_RE = re.compile(r"^\| AC-")
NOTE_RE = re.compile(r"^- (AC-[A-Z0-9-]+): (.+)$")
REQUIRED = (
    "ac_id",
    "summary",
    "source",
    "tasks",
    "level",
    "harness",
    "test_id",
    "test_path",
    "data",
    "llm_mode",
    "status",
)


AC_ID_RE = re.compile(r"^AC-(CORE|ANALYZER|FRONTEND|CIRUNNER|MCP|INFRA|E2E)-(\d{3})$")


def module_of(ac_id: str) -> str:
    match = AC_ID_RE.fullmatch(ac_id)
    if not match:
        raise ValueError(ac_id)
    return match.group(1)


def number_of(ac_id: str) -> int:
    match = AC_ID_RE.fullmatch(ac_id)
    if not match:
        raise ValueError(ac_id)
    return int(match.group(2))


def run_git(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )


def fail_git(proc: subprocess.CompletedProcess[str], errors: list[str], what: str) -> bool:
    if proc.returncode == 0:
        return False
    detail = (proc.stderr or proc.stdout or "").strip().splitlines()
    tail = detail[-1] if detail else f"код {proc.returncode}"
    errors.append(f"{what}: {tail}")
    return True


def tag_state(errors: list[str], warnings: list[str]) -> tuple[str, bool]:
    """Коммит локального тега.

    Код 1 у show-ref значит, что тега нет: предупреждение и сверка с рабочим деревом.
    Другой ненулевой код - ошибка git, её нельзя принимать за отсутствие тега.
    """
    listed = run_git(["show-ref", "--verify", "--quiet", f"refs/tags/{TAG}"])
    if listed.returncode == 1:
        warnings.append(
            f"тег {TAG} не найден в репозитории, docs/acceptance сверены с рабочим деревом"
        )
        return "", False
    if listed.returncode != 0:
        fail_git(listed, errors, f"не проверен тег {TAG}")
        return "", False
    proc = run_git(["rev-parse", "--verify", f"{TAG}^{{commit}}"])
    if fail_git(proc, errors, f"тег {TAG} есть, но его коммит не прочитан"):
        return "", False
    return proc.stdout.strip(), True


def acceptance_blobs(errors: list[str], from_tag: bool) -> tuple[list[tuple[str, str]], str]:
    if from_tag:
        listing = run_git(["ls-tree", "-r", "--name-only", TAG, "docs/acceptance"])
        if fail_git(listing, errors, "не прочитан каталог приёмки тега"):
            return [], "на теге"
        paths = [line for line in listing.stdout.splitlines() if line.endswith(".md")]
        if not paths:
            errors.append("на теге нет docs/acceptance/*.md")
            return [], "на теге"
        blobs: list[tuple[str, str]] = []
        for path in paths:
            show = run_git(["show", f"{TAG}:{path}"])
            if fail_git(show, errors, f"не прочитан {path} на теге"):
                continue
            blobs.append((path, show.stdout))
        return blobs, "на теге"
    directory = ROOT / "docs" / "acceptance"
    paths = sorted(directory.glob("*.md"))
    if not paths:
        errors.append("в рабочем дереве нет docs/acceptance/*.md")
        return [], "в рабочем дереве"
    blobs = [
        (path.relative_to(ROOT).as_posix(), path.read_text(encoding="utf-8")) for path in paths
    ]
    return blobs, "в рабочем дереве"


def acceptance_ids(errors: list[str], from_tag: bool) -> dict[str, str]:
    blobs, where = acceptance_blobs(errors, from_tag)
    found: dict[str, str] = {}
    for path, text in blobs:
        for line_no, line in enumerate(text.splitlines(), 1):
            match = AC_RE.match(line)
            if not match:
                continue
            ac_id = match.group(1)
            if ac_id in found:
                errors.append(f"{ac_id} повторяется: {found[ac_id]} и {path}:{line_no}")
                continue
            found[ac_id] = path
    if not found and errors:
        return {}
    counts = Counter(module_of(ac_id) for ac_id in found)
    for module, expected in EXPECTED_COUNTS.items():
        if counts[module] != expected:
            errors.append(f"{where} {module} {counts[module]}, для {TAG} ожидается {expected}")
    if len(found) != EXPECTED_TOTAL:
        errors.append(f"{where} {len(found)} AC, для {TAG} ожидается {EXPECTED_TOTAL}")
    return found


def acceptance_drift(errors: list[str]) -> None:
    proc = run_git(["diff", "--exit-code", TAG, "--", "docs/acceptance"])
    if proc.returncode == 0:
        return
    if proc.returncode != 1:
        fail_git(proc, errors, "не сравнены docs/acceptance с тегом")
        return
    stat = run_git(["diff", "--stat", TAG, "--", "docs/acceptance"])
    short = stat.stdout.strip().splitlines()
    tail = short[-1] if short else "есть diff"
    errors.append(
        f"docs/acceptance в рабочем дереве расходится с тегом {TAG}. "
        f"Матрица ведётся по тегу. {tail}"
    )


def load_yaml(errors: list[str]) -> dict[str, object]:
    if not YAML_PATH.is_file():
        errors.append("нет docs/testing/traceability.yaml")
        return {}
    try:
        loaded = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        errors.append(f"traceability.yaml не разбирается: {exc}")
        return {}
    if not isinstance(loaded, dict):
        errors.append("traceability.yaml должен быть объектом")
        return {}
    return loaded


def load_backlog(errors: list[str]) -> dict[str, list[dict[str, object]]]:
    try:
        loaded = yaml.safe_load(BACKLOG_PATH.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        errors.append(f"backlog.yaml не разбирается: {exc}")
        return {}
    tasks = loaded.get("tasks") if isinstance(loaded, dict) else None
    if not isinstance(tasks, list):
        errors.append("в backlog.yaml нет списка tasks")
        return {}
    by_ac: dict[str, list[dict[str, object]]] = {}
    issues: list[int] = []
    for task in tasks:
        if not isinstance(task, dict):
            errors.append("задача бэклога не объект")
            continue
        issue = task.get("issue")
        if not isinstance(issue, int):
            errors.append(f"{task.get('id')}: нет целого issue")
            continue
        issues.append(issue)
        row = {"id": task.get("id"), "issue": issue, "repo": task.get("repo")}
        for ac_id in task.get("ac_ids") or []:
            by_ac.setdefault(str(ac_id), []).append(row)
    for rows in by_ac.values():
        rows.sort(key=lambda item: int(item["issue"]))
    if set(issues) != CANONICAL_ISSUES or len(issues) != len(set(issues)):
        errors.append("номера issues бэклога должны быть ровно #3-#78 без повторов")
    return by_ac


def plain(value: object, field: str, ac_id: str, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{ac_id}: пустое поле {field}")
        return ""
    if "\n" in value or "|" in value:
        errors.append(f"{ac_id}: поле {field} содержит перенос или символ |")
    return value


def check_test_ref(
    ac_id: str,
    test_id: object,
    test_path: object,
    level: str,
    seq: int,
    seen_ids: set[str],
    seen_paths: set[str],
    errors: list[str],
) -> None:
    module = module_of(ac_id)
    expected_id = f"T-{module}-{number_of(ac_id):03d}-{seq:02d}"
    if test_id != expected_id:
        errors.append(f"{ac_id}: test_id {test_id}, ожидается {expected_id}")
    if not isinstance(test_id, str):
        return
    if test_id in seen_ids:
        errors.append(f"повтор test_id {test_id}")
    seen_ids.add(test_id)
    if not isinstance(test_path, str) or not test_path.startswith(LEVEL_PREFIX[level]):
        errors.append(f"{ac_id}: путь {test_path} не в {LEVEL_PREFIX.get(level)}")
        return
    if "\\" in test_path or test_path in seen_paths:
        errors.append(f"{ac_id}: путь {test_path} повторяется или содержит обратный слэш")
    seen_paths.add(test_path)


def check_items(
    document: dict[str, object],
    tag_ids: dict[str, str],
    backlog: dict[str, list[dict[str, object]]],
    commit: str,
    errors: list[str],
    warnings: list[str],
) -> list[dict[str, object]]:
    if document.get("spec_tag") != TAG:
        errors.append(f"spec_tag {document.get('spec_tag')}, ожидается {TAG}")
    if commit:
        spec_commit = document.get("spec_commit")
        if "spec_commit" not in document or spec_commit is None or spec_commit == "":
            warnings.append(
                f"тег {TAG} есть, поле spec_commit в матрице отсутствует, "
                "docs/acceptance сверены с тегом"
            )
        elif spec_commit != commit:
            errors.append(f"spec_commit {spec_commit}, тег указывает на {commit}")
    raw_items = document.get("items")
    if not isinstance(raw_items, list):
        errors.append("в матрице нет списка items")
        return []
    items = [item for item in raw_items if isinstance(item, dict)]
    if len(items) != len(raw_items):
        errors.append("элемент матрицы должен быть объектом")
    if document.get("ac_count") != len(items):
        errors.append(f"ac_count {document.get('ac_count')} не равен числу items {len(items)}")
    seen: set[str] = set()
    seen_ids: set[str] = set()
    seen_paths: set[str] = set()
    for item in items:
        ac_id = str(item.get("ac_id") or "")
        if AC_ID_RE.fullmatch(ac_id) is None:
            errors.append(f"неизвестный AC-ID {ac_id}")
            continue
        if ac_id in seen:
            errors.append(f"повтор {ac_id} в матрице")
        seen.add(ac_id)
        for field in REQUIRED:
            if field not in item:
                errors.append(f"{ac_id}: нет поля {field}")
        plain(item.get("summary"), "summary", ac_id, errors)
        plain(item.get("data"), "data", ac_id, errors)
        if item.get("source") != tag_ids.get(ac_id):
            errors.append(f"{ac_id}: source {item.get('source')}, в приёмке {tag_ids.get(ac_id)}")
        level = str(item.get("level") or "")
        harness = str(item.get("harness") or "")
        mode = str(item.get("llm_mode") or "")
        status = str(item.get("status") or "")
        if level not in LEVELS:
            errors.append(f"{ac_id}: неизвестный уровень {level}")
        if harness not in HARNESSES:
            errors.append(f"{ac_id}: неизвестный стенд {harness}")
        if level in HARNESS_BY_LEVEL and harness not in HARNESS_BY_LEVEL[level]:
            errors.append(f"{ac_id}: стенд {harness} не сочетается с уровнем {level}")
        if mode not in LLM_MODES:
            errors.append(f"{ac_id}: неизвестный режим LLM {mode}")
        if status not in STATUSES:
            errors.append(f"{ac_id}: неизвестный статус {status}")
        tasks = item.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append(f"{ac_id}: нет задач бэклога")
        else:
            normalized = []
            for task in tasks:
                if not isinstance(task, dict):
                    errors.append(f"{ac_id}: задача не объект")
                    continue
                normalized.append(
                    {"id": task.get("id"), "issue": task.get("issue"), "repo": task.get("repo")}
                )
            expected = backlog.get(ac_id, [])
            if normalized != expected:
                if ac_id in BACKLOG_DEFERRED and not expected:
                    pass
                else:
                    errors.append(f"{ac_id}: задачи {normalized} не совпали с бэклогом {expected}")
        if level in LEVEL_PREFIX:
            check_test_ref(
                ac_id,
                item.get("test_id"),
                item.get("test_path"),
                level,
                1,
                seen_ids,
                seen_paths,
                errors,
            )
        extras = item.get("extra_tests") or []
        if extras and not isinstance(extras, list):
            errors.append(f"{ac_id}: extra_tests должен быть списком")
            extras = []
        for offset, extra in enumerate(extras, start=2):
            if not isinstance(extra, dict):
                errors.append(f"{ac_id}: дополнительный тест не объект")
                continue
            extra_level = str(extra.get("level") or "")
            extra_harness = str(extra.get("harness") or "")
            if extra_level not in LEVELS or extra_harness not in HARNESS_BY_LEVEL.get(extra_level, ()):
                errors.append(f"{ac_id}: дополнительный тест имеет уровень {extra_level}/{extra_harness}")
            plain(extra.get("summary"), "extra.summary", ac_id, errors)
            if extra_level in LEVEL_PREFIX:
                check_test_ref(
                    ac_id,
                    extra.get("test_id"),
                    extra.get("test_path"),
                    extra_level,
                    offset,
                    seen_ids,
                    seen_paths,
                    errors,
                )
    tag_set = set(tag_ids)
    missing = sorted(tag_set - seen)
    extra = sorted(seen - tag_set)
    for ac_id in missing:
        errors.append(f"{ac_id} есть в приёмке и нет в матрице")
    for ac_id in extra:
        errors.append(f"{ac_id} есть в матрице и нет в приёмке")
    backlog_set = set(backlog)
    for ac_id in sorted(tag_set - backlog_set):
        message = f"{ac_id} есть в приёмке и нет в backlog.yaml"
        if ac_id in BACKLOG_DEFERRED:
            warnings.append(f"{message}: backlog обновит Разработчик, это не ошибка")
        else:
            errors.append(message)
    for ac_id in sorted(backlog_set - tag_set):
        errors.append(f"{ac_id} есть в backlog.yaml и нет в приёмке")
    policy = document.get("policy") if isinstance(document.get("policy"), dict) else {}
    valid_items = [
        item for item in items if AC_ID_RE.fullmatch(str(item.get("ac_id") or ""))
    ]

    def ac_sort(values: object) -> list[str]:
        raw = [str(value) for value in values] if isinstance(values, list) else []
        valid = [value for value in raw if AC_ID_RE.fullmatch(value)]
        if len(valid) != len(raw):
            errors.append(f"в policy есть идентификатор вне формата AC: {raw}")
        return sorted(valid, key=lambda value: (module_of(value), number_of(value)))

    bridge = ac_sort(
        [item["ac_id"] for item in valid_items if item.get("llm_mode") == "bridge"]
    )
    real = ac_sort([item["ac_id"] for item in valid_items if item.get("llm_mode") == "real"])
    if bridge != ac_sort(policy.get("llm_bridge")):
        errors.append(
            f"policy.llm_bridge {policy.get('llm_bridge')} не совпал со строками {bridge}"
        )
    if real != ac_sort(policy.get("llm_real")):
        errors.append(f"policy.llm_real {policy.get('llm_real')} не совпал со строками {real}")
    check_coverage(document.get("coverage"), valid_items, errors)
    return valid_items


def check_coverage(coverage: object, items: list[dict[str, object]], errors: list[str]) -> None:
    if not isinstance(coverage, dict):
        errors.append("нет блока coverage")
        return
    modules: Counter[str] = Counter(module_of(str(item["ac_id"])) for item in items)
    levels: Counter[str] = Counter(str(item.get("level")) for item in items)
    modes: Counter[str] = Counter(str(item.get("llm_mode")) for item in items)
    harnesses: Counter[str] = Counter(str(item.get("harness")) for item in items)
    expect_modules = {name: modules[name] for name in MODULES}
    expect_levels = {name: levels[name] for name in LEVELS}
    expect_modes = {name: modes[name] for name in LLM_MODES}
    expect_harnesses = {name: harnesses[name] for name in HARNESSES}
    if coverage.get("modules") != expect_modules:
        errors.append(f"coverage.modules {coverage.get('modules')} != {expect_modules}")
    if coverage.get("levels") != expect_levels:
        errors.append(f"coverage.levels {coverage.get('levels')} != {expect_levels}")
    if coverage.get("llm_modes") != expect_modes:
        errors.append(f"coverage.llm_modes {coverage.get('llm_modes')} != {expect_modes}")
    if coverage.get("harnesses") != expect_harnesses:
        errors.append(f"coverage.harnesses {coverage.get('harnesses')} != {expect_harnesses}")
    by_level = coverage.get("by_module_level")
    by_mode = coverage.get("by_module_llm")
    if not isinstance(by_level, dict) or not isinstance(by_mode, dict):
        errors.append("coverage.by_module_level или by_module_llm не объект")
        return
    if isinstance(by_level, dict):
        for module in MODULES:
            row = by_level.get(module)
            if not isinstance(row, dict):
                errors.append(f"нет coverage.by_module_level.{module}")
                continue
            actual = Counter(
                str(item.get("level"))
                for item in items
                if module_of(str(item["ac_id"])) == module
            )
            expect = {level: actual[level] for level in LEVELS}
            if {key: int(row.get(key, -1)) for key in LEVELS} != expect:
                errors.append(f"coverage {module} по уровням {row} != {expect}")
    if isinstance(by_mode, dict):
        for module in MODULES:
            row = by_mode.get(module)
            if not isinstance(row, dict):
                errors.append(f"нет coverage.by_module_llm.{module}")
                continue
            actual = Counter(
                str(item.get("llm_mode"))
                for item in items
                if module_of(str(item["ac_id"])) == module
            )
            expect = {mode: actual[mode] for mode in LLM_MODES}
            if {key: int(row.get(key, -1)) for key in LLM_MODES} != expect:
                errors.append(f"coverage {module} по LLM {row} != {expect}")


def cells(line: str) -> list[str]:
    parts = line.split("|")
    return [part.strip() for part in parts[1:-1]]


def task_cell(tasks: object) -> str:
    if not isinstance(tasks, list):
        return ""
    return ", ".join(f"{task['id']} (#{task['issue']})" for task in tasks)


def refs(item: dict[str, object], field: str) -> str:
    values = [str(item.get(field) or "")]
    for extra in item.get("extra_tests") or []:
        if isinstance(extra, dict):
            values.append(str(extra.get(field) or ""))
    return ", ".join(values)


def check_markdown(items: list[dict[str, object]], errors: list[str]) -> None:
    if not MD_PATH.is_file():
        errors.append("нет docs/testing/traceability.md")
        return
    text = MD_PATH.read_text(encoding="utf-8")
    for char, name in (("\u2014", "emdash"), ("\u2013", "endash")):
        if char in text or char in YAML_PATH.read_text(encoding="utf-8"):
            errors.append(f"в матрице есть символ {name}")
            break
    rows: dict[str, list[str]] = {}
    for line in text.splitlines():
        if not ROW_RE.match(line):
            continue
        parsed = cells(line)
        if len(parsed) != 10:
            errors.append(f"строка матрицы не из 10 колонок: {line[:80]}")
            continue
        ac_id = parsed[0]
        if ac_id in rows:
            errors.append(f"{ac_id} повторяется в traceability.md")
        rows[ac_id] = parsed
    for item in items:
        ac_id = str(item["ac_id"])
        parsed = rows.get(ac_id)
        if parsed is None:
            errors.append(f"{ac_id} нет в таблице traceability.md")
            continue
        expected = [
            ac_id,
            str(item.get("summary") or ""),
            task_cell(item.get("tasks")),
            str(item.get("level") or ""),
            str(item.get("harness") or ""),
            refs(item, "test_id"),
            refs(item, "test_path"),
            str(item.get("data") or ""),
            str(item.get("llm_mode") or ""),
            str(item.get("status") or ""),
        ]
        if parsed != expected:
            errors.append(f"{ac_id}: строка markdown не совпала с yaml")
    for ac_id in sorted(set(rows) - {str(item["ac_id"]) for item in items}):
        errors.append(f"{ac_id} есть в markdown и нет в yaml")
    check_notes(text, items, errors)
    check_summary_tables(text, items, errors)


def section(text: str, start: str, end: str) -> str:
    begin = text.find(start)
    if begin < 0:
        return ""
    finish = text.find(end, begin + len(start))
    if finish < 0:
        finish = len(text)
    return text[begin:finish]


def check_notes(text: str, items: list[dict[str, object]], errors: list[str]) -> None:
    body = section(text, "## Примечания", "## Сводка покрытия")
    if not body:
        errors.append("в traceability.md нет раздела примечаний")
        return
    found: dict[str, str] = {}
    for line in body.splitlines():
        match = NOTE_RE.match(line)
        if match:
            found[match.group(1)] = match.group(2)
    expected = {
        str(item["ac_id"]): str(item["notes"])
        for item in items
        if isinstance(item.get("notes"), str)
    }
    if found != expected:
        missing = sorted(set(expected) - set(found))
        extra = sorted(set(found) - set(expected))
        if missing:
            errors.append(f"в примечаниях markdown нет {', '.join(missing)}")
        if extra:
            errors.append(f"лишние примечания markdown: {', '.join(extra)}")
        for ac_id in sorted(set(expected) & set(found)):
            if found[ac_id] != expected[ac_id]:
                errors.append(f"примечание {ac_id} не совпало с yaml")


def table_after(text: str, heading: str) -> list[list[str]]:
    chunk = text.split(heading, 1)
    if len(chunk) != 2:
        return []
    rows = []
    started = False
    for line in chunk[1].splitlines():
        if line.startswith("|"):
            started = True
            rows.append(cells(line))
            continue
        if started:
            break
    return rows[2:] if len(rows) >= 2 else []


def check_summary_tables(text: str, items: list[dict[str, object]], errors: list[str]) -> None:
    summary = f"Число AC в матрице: {EXPECTED_TOTAL}. Число AC на теге {TAG}: {EXPECTED_TOTAL}."
    if summary not in text:
        errors.append(f"в сводке нет строки про {EXPECTED_TOTAL} AC")
    level_rows = table_after(text, "### По модулям и уровням")
    mode_rows = table_after(text, "### По модулям и режиму LLM")
    harness_rows = table_after(text, "### По стендам")
    by_level: dict[str, Counter[str]] = {name: Counter() for name in MODULES}
    by_mode: dict[str, Counter[str]] = {name: Counter() for name in MODULES}
    harnesses: Counter[str] = Counter()
    for item in items:
        module = module_of(str(item["ac_id"]))
        by_level[module][str(item.get("level"))] += 1
        by_mode[module][str(item.get("llm_mode"))] += 1
        harnesses[str(item.get("harness"))] += 1
    expect_levels = []
    for module in MODULES:
        expect_levels.append(
            [
                module,
                str(sum(by_level[module].values())),
                *[str(by_level[module][level]) for level in LEVELS],
            ]
        )
    expect_levels.append(
        ["Итого", str(EXPECTED_TOTAL), *[str(sum(by_level[m][level] for m in MODULES)) for level in LEVELS]]
    )
    if level_rows != expect_levels:
        errors.append("таблица модулей и уровней в markdown не совпала с yaml")
    expect_modes = [
        [module, *[str(by_mode[module][mode]) for mode in LLM_MODES]] for module in MODULES
    ]
    expect_modes.append(["Итого", *[str(sum(by_mode[m][mode] for m in MODULES)) for mode in LLM_MODES]])
    if mode_rows != expect_modes:
        errors.append("таблица режимов LLM в markdown не совпала с yaml")
    expect_harness = [[name, str(harnesses[name])] for name in HARNESSES]
    expect_harness.append(["Итого", str(EXPECTED_TOTAL)])
    if harness_rows != expect_harness:
        errors.append("таблица стендов в markdown не совпала с yaml")


def collect() -> tuple[list[str], list[str], str, bool]:
    errors: list[str] = []
    warnings: list[str] = []
    commit, from_tag = tag_state(errors, warnings)
    tag_ids = acceptance_ids(errors, from_tag)
    if from_tag:
        acceptance_drift(errors)
    document = load_yaml(errors)
    backlog = load_backlog(errors)
    items: list[dict[str, object]] = []
    if document and tag_ids and backlog:
        items = check_items(document, tag_ids, backlog, commit, errors, warnings)
    if items:
        check_markdown(items, errors)
    return errors, warnings, commit, from_tag


def main() -> int:
    errors, warnings, commit, from_tag = collect()
    for warning in warnings:
        print(f"предупреждение: {warning}")
    if errors:
        print("\n".join(errors))
        return 1
    print("check_traceability: ok")
    if from_tag:
        print(f"tag {TAG} {commit}")
    else:
        print(f"tag {TAG} отсутствует, сверка по рабочему дереву")
    print(f"AC {EXPECTED_TOTAL}")
    counts = ", ".join(f"{name} {EXPECTED_COUNTS[name]}" for name in MODULES)
    print(counts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
