#!/usr/bin/env python3
"""Собирает docs/backlog.md из docs/backlog.yaml.

Запуск без флагов перезаписывает markdown. Флаг --check завершается с кодом 1,
если записанный файл отличается от сборки. Markdown руками не правят.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
YAML_PATH = ROOT / "docs" / "backlog.yaml"
MD_PATH = ROOT / "docs" / "backlog.md"

STAGES = (
    ("S0", "S0. CI"),
    ("S1", "S1. Вертикальный MVP"),
    ("S2", "S2. Обновления и CI runner"),
    ("S3", "S3. Поиск и MCP"),
    ("S4", "S4. Админка, резолвер, диагност"),
    ("S5", "S5. Демо, мост и сквозные сценарии"),
)

INTRO = """# Бэклог

Поле **Модель** - это `model_tier`, класс работы. С 2026-12-17 03:52 и до отдельной отмены TwoAndEight новые и продолженные агенты T1-T4 запускаются на `grok-4.7` с параметрами `{"reasoning_effort":"xhigh","context":"500k"}`. Поле в таблице при этом не меняют: после отмены оно снова выбирает матрицу Claude из [engineering-standards.md](engineering-standards.md), раздел 14. С 90% недельного лимита новые запуски не делаются, если оркестратор записал эту долю.

Срока нет. Список ниже полный, его не сокращают ради скорости. Одновременно не больше 4 агентов, чтобы изменения оставались согласованными. Волна ждёт, пока предыдущая влита. `depends_on` соблюдается и внутри волны: задача не стартует, пока не влиты задачи из её списка, даже если номер волны тот же. Так `T-CORE-018` в волне 8 ждёт `T-AN-010`.

Статус, PR и sha сюда пишет Разработчик после мёрджа. Cloud agent пишет их в PR и в `docs/status/<TASK-ID>.md`.

Номер GitHub issue лежит в поле `issue` и попадает в колонку Issue. Поле заполняет [../scripts/create-issues.py](../scripts/create-issues.py).

DoD каждой задачи включает README сервиса и сверку контракта с `docs/contracts`. У задачи есть хотя бы один AC-ID.

Этот файл собран [../scripts/render_backlog.py](../scripts/render_backlog.py) из [backlog.yaml](backlog.yaml). Его не правят руками: CI сравнивает сборку с файлом.
"""


def load_tasks() -> list[dict]:
    data = yaml.safe_load(YAML_PATH.read_text(encoding="utf-8"))
    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise SystemExit("backlog.yaml: нет списка tasks")
    return tasks


def rel_spec(ref: str) -> str:
    prefix = "docs/"
    if ref.startswith(prefix):
        return ref[len(prefix) :]
    return ref


def one_line(text: str) -> str:
    return " ".join(text.split())


def mermaid(tasks: list[dict]) -> str:
    by_wave: dict[int, list[str]] = {}
    for task in tasks:
        by_wave.setdefault(int(task["wave"]), []).append(task["id"])
    waves = sorted(by_wave)
    lines = ["```mermaid", "flowchart LR"]
    for wave in waves:
        ids = ", ".join(by_wave[wave])
        lines.append(f'  W{wave}["Волна {wave}: {ids}"]')
        if wave != waves[0]:
            prev = waves[waves.index(wave) - 1]
            lines.append(f"  W{prev} --> W{wave}")
    lines.append("```")
    return "\n".join(lines)


def task_block(task: dict) -> str:
    deps = task.get("depends_on") or []
    dep_line = "Зависит от волны: " + (", ".join(deps) if deps else "нет")
    refs = task.get("spec_refs") or []
    if not refs:
        raise SystemExit(f"{task['id']}: нет spec_refs")
    spec = ", ".join(f"[{rel_spec(ref)}]({rel_spec(ref)})" for ref in refs)
    acs = task.get("ac_ids") or []
    if not acs:
        raise SystemExit(f"{task['id']}: нет ac_ids")
    body = one_line(task.get("body") or "")
    if not body:
        raise SystemExit(f"{task['id']}: нет body")
    return "\n".join(
        [
            f"### {task['id']}. {task['title']}",
            "",
            body,
            "",
            f"Спека: {spec}",
            "",
            "AC: " + ", ".join(acs),
            "",
            dep_line,
            "",
        ]
    )


def issue_cell(task: dict) -> str:
    raw = task.get("issue")
    if raw in (None, "", 0, "0"):
        return ""
    try:
        number = int(raw)
    except (TypeError, ValueError):
        raise SystemExit(f"{task.get('id')}: поле issue не число: {raw}")
    if number <= 0:
        return ""
    return f"[#{number}](https://github.com/t1menar/daas-infra/issues/{number})"


def table(tasks: list[dict]) -> str:
    rows = [
        "| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for task in tasks:
        cells = [
            task["id"],
            issue_cell(task),
            task["title"],
            task["repo"],
            str(task["wave"]),
            task["model_tier"],
            task.get("status") or "open",
            task.get("pr") or "",
            task.get("sha") or "",
        ]
        line = "| " + " | ".join(cells) + " |"
        while " |  |" in line:
            line = line.replace(" |  |", " | |")
        rows.append(line)
    return "\n".join(rows)


def render(tasks: list[dict]) -> str:
    known = {code for code, _title in STAGES}
    indexed = list(enumerate(tasks))
    by_stage: dict[str, list[dict]] = {code: [] for code, _title in STAGES}
    for index, task in indexed:
        stage = task.get("stage")
        if stage not in known:
            raise SystemExit(f"{task.get('id')}: неизвестный stage {stage}")
        task = dict(task)
        task["_index"] = index
        by_stage[stage].append(task)
    for stage_tasks in by_stage.values():
        stage_tasks.sort(key=lambda item: (int(item["wave"]), item["_index"]))

    parts = [INTRO.rstrip(), "", mermaid(tasks), ""]
    for code, title in STAGES:
        stage_tasks = by_stage[code]
        parts.append(f"## {title}")
        parts.append("")
        parts.append(table(stage_tasks))
        parts.append("")
        for task in stage_tasks:
            parts.append(task_block(task).rstrip())
            parts.append("")
    text = "\n".join(parts).rstrip() + "\n"
    return text


def main() -> int:
    check = "--check" in sys.argv[1:]
    text = render(load_tasks())
    current = MD_PATH.read_text(encoding="utf-8") if MD_PATH.exists() else ""
    if check:
        if current != text:
            print("backlog.md расходится со сборкой из backlog.yaml", file=sys.stderr)
            print("запустите: python3 scripts/render_backlog.py", file=sys.stderr)
            return 1
        print("backlog.md совпадает с backlog.yaml")
        return 0
    MD_PATH.write_text(text, encoding="utf-8")
    print(f"записан {MD_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
