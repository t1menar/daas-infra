#!/usr/bin/env python3
"""Идемпотентно создаёт issues из docs/backlog.yaml. Сам скрипт issues не создаёт, пока его не запустили.

Не запускать до утверждения спеки.
Поле model_tier - класс работы. Имя модели на момент запуска выбирает оркестратор:
до 80% лимита матрица Claude, с 80% grok-4.7, с 90% скрипт запускать нельзя.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BACKLOG = ROOT / "docs" / "backlog.yaml"

TIERS = {
    "T1": ("claude-opus-5-5", {"effort": "xhigh", "context": "1m"}),
    "T2": ("claude-opus-5-5", {"effort": "high", "context": "1m"}),
    "T3": ("claude-sonnet-5-5", {"reasoning_effort": "high", "context": "1m"}),
    "T4": ("claude-haiku-5-5", {"reasoning_effort": "high", "context": "1m"}),
}


def existing_titles() -> set[str]:
    proc = subprocess.run(
        ["gh", "issue", "list", "--state", "all", "--limit", "200", "--json", "title"],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(proc.stdout or "[]")
    return {item["title"] for item in data}


def body(task: dict) -> str:
    tier = task["model_tier"]
    model, params = TIERS[tier]
    lines = [
        f"TASK-ID: {task['id']}",
        f"model_tier: {tier}",
        f"Модель в режиме claude-matrix: {model}",
        f"model_params: {json.dumps(params, ensure_ascii=False)}",
        "С 80% недельного лимита новый агент идёт на grok-4.7, это поле не переписывают.",
        "С 90% новый агент не запускают.",
        "",
        task["body"],
        "",
        "Спека:",
    ]
    lines += [f"- {ref}" for ref in task["spec_refs"]]
    lines.append("")
    lines.append("AC: " + (", ".join(task["ac_ids"]) if task["ac_ids"] else "нет"))
    lines.append("Зависит от: " + (", ".join(task["depends_on"]) if task["depends_on"] else "нет"))
    lines.append("")
    lines.append("DoD:")
    lines += [f"- {item}" for item in task["dod"]]
    return "\n".join(lines)


def main() -> int:
    raw = BACKLOG.read_text(encoding="utf-8")
    # Файл начинается с комментариев.
    doc = yaml.safe_load(raw)
    titles = existing_titles()
    for task in doc["tasks"]:
        title = f"[{task['id']}] {task['title']}"
        if title in titles:
            print("skip", task["id"])
            continue
        cmd = [
            "gh", "issue", "create",
            "--title", title,
            "--body", body(task),
        ]
        for label in task["labels"]:
            cmd.extend(["--label", label])
        subprocess.run(cmd, check=True)
        print("created", task["id"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
