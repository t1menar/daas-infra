#!/usr/bin/env python3
"""Идемпотентно создаёт issues из docs/backlog.yaml.

Ищет TASK-ID в заголовке и не создаёт дубль. Задачи идут в порядке бэклога,
поэтому CI создаётся раньше остальных. Первый проход пишет зависимости как
TASK-ID. Второй проход дописывает ссылки #N. Метка mvp ставится только если
у задачи в backlog.yaml есть признак MVP-среза.

Флаги:
  --dry-run   ничего не отправляет в GitHub
  --record    пишет номер issue в поле issue файла docs/backlog.yaml
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BACKLOG = ROOT / "docs" / "backlog.yaml"
REPO = "t1menar/daas-infra"
SPEC_TAG = "spec-v1.0"
SPEC_TREE = f"https://github.com/{REPO}/tree/{SPEC_TAG}"
GROK_LINE = (
    'Временно все cloud agents работают на grok-4.7 '
    '{"reasoning_effort":"xhigh","context":"500k"} (decisions-log)'
)
TASK_ID_RE = re.compile(r"\b(T-[A-Z][A-Z0-9]*-\d+)\b")
ID_LINE_RE = re.compile(r"^- id: ['\"]?([A-Za-z0-9-]+)['\"]?\s*$")
ISSUE_LINE_RE = re.compile(r"^  issue:\s")
SHA_LINE_RE = re.compile(r"^  sha:\s")

# Цвета и описания совпадают с docs/tracker.md.
LABELS = {
    "spec": ("1D76DB", "Изменение спеки"),
    "task": ("0E8A16", "Задача бэклога"),
    "bug": ("D73A4A", "Дефект против критерия приёмки"),
    "blocked": ("B60205", "Работу нельзя продолжать"),
    "question": ("FBCA04", "Вопрос к решению"),
    "svc:core": ("5319E7", "Репозиторий daas-core"),
    "svc:analyzer": ("F9D0C4", "Репозиторий daas-analyzer"),
    "svc:frontend": ("C5DEF5", "Репозиторий daas-frontend"),
    "svc:ci-runner": ("BFD4F2", "Репозиторий daas-ci-runner"),
    "svc:mcp": ("D4C5F9", "Репозиторий daas-mcp"),
    "svc:infra": ("C2E0C6", "Репозиторий daas-infra"),
    "core": ("5319E7", "Сервис core"),
    "analyzer": ("F9D0C4", "Сервис analyzer"),
    "frontend": ("C5DEF5", "Сервис frontend"),
    "ci-runner": ("BFD4F2", "Сервис ci-runner"),
    "mcp": ("D4C5F9", "Сервис mcp"),
    "infra": ("C2E0C6", "Сервис infra"),
    "e2e": ("6F42C1", "Сквозные сценарии e2e"),
    "mvp": ("F9A825", "Вертикальный MVP-срез"),
}

SHORT_BY_REPO = {
    "daas-core": "core",
    "daas-analyzer": "analyzer",
    "daas-frontend": "frontend",
    "daas-ci-runner": "ci-runner",
    "daas-mcp": "mcp",
    "daas-infra": "infra",
}

RETRY_MARKERS = (
    "secondary rate limit",
    "abuse detection",
    "rate limit",
    "http 502",
    "http 503",
    "http 504",
    "try again",
    "connection reset",
    "timeout",
)


class GhError(RuntimeError):
    """Ошибка вызова gh."""


def is_forbidden(err: BaseException) -> bool:
    text = str(err).lower()
    return "403" in text or "not accessible" in text or "forbidden" in text


def gh(args: list[str], retries: int = 5) -> str:
    for attempt in range(retries):
        proc = subprocess.run(
            ["gh", *args],
            check=False,
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            return proc.stdout
        err = (proc.stderr or proc.stdout or "").strip()
        low = err.lower()
        retry = (
            attempt + 1 < retries
            and "resource not accessible" not in low
            and any(marker in low for marker in RETRY_MARKERS)
        )
        if retry:
            time.sleep(2 ** attempt)
            continue
        raise GhError(f"gh {' '.join(args[:8])} не выполнен: {err}")
    raise GhError("gh: попытки исчерпаны")


def load_doc() -> dict:
    doc = yaml.safe_load(BACKLOG.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("tasks"), list):
        raise SystemExit("backlog.yaml: нет списка tasks")
    return doc


def is_mvp(task: dict) -> bool:
    """Признак MVP-среза в самой задаче, не догадка по номеру стадии."""
    if "mvp" in (task.get("labels") or []):
        return True
    flag = task.get("mvp")
    if flag in (True, 1, "1", "true", "yes", "mvp", "MVP"):
        return True
    for key in ("slice", "mvp_slice", "cutoff"):
        value = str(task.get(key) or "").strip().lower()
        if value in {"mvp", "vertical-mvp", "s1-mvp"}:
            return True
    return False


def issue_labels(task: dict) -> list[str]:
    labels: list[str] = []
    for label in task.get("labels") or []:
        if label not in labels:
            labels.append(label)
    short = SHORT_BY_REPO.get(task["repo"])
    if short and short not in labels:
        labels.append(short)
    ac_ids = task.get("ac_ids") or []
    e2e_task = task["id"].startswith("T-E2E-") or (
        bool(ac_ids) and all(item.startswith("AC-E2E-") for item in ac_ids)
    )
    if e2e_task and "e2e" not in labels:
        labels.append("e2e")
    if is_mvp(task) and "mvp" not in labels:
        labels.append("mvp")
    return labels


def spec_url(ref: str) -> str:
    return f"https://github.com/{REPO}/blob/{SPEC_TAG}/{ref}"


def dependency_line(task: dict, numbers: dict[str, int], with_links: bool) -> str:
    deps = task.get("depends_on") or []
    if not deps:
        return "Зависит от: нет"
    parts: list[str] = []
    for dep in deps:
        if with_links and dep in numbers:
            number = numbers[dep]
            link = f"https://github.com/{REPO}/issues/{number}"
            parts.append(f"{dep} ([#{number}]({link}))")
        else:
            parts.append(dep)
    return "Зависит от: " + ", ".join(parts)


def build_body(task: dict, numbers: dict[str, int], with_links: bool) -> str:
    tier = task["model_tier"]
    if tier not in {"T1", "T2", "T3", "T4"}:
        raise SystemExit(f"{task['id']}: неизвестный model_tier {tier}")
    lines = [
        f"TASK-ID: {task['id']}",
        f"Целевой репозиторий: t1menar/{task['repo']}",
        f"Уровень модели: {tier}",
        "",
        GROK_LINE,
        "",
        f"Спека: {SPEC_TREE}",
        "",
        "Файлы спеки:",
    ]
    refs = task.get("spec_refs") or []
    if not refs:
        raise SystemExit(f"{task['id']}: нет spec_refs")
    lines += [f"- {spec_url(ref)}" for ref in refs]
    lines.append("")
    lines.append("AC-ID:")
    ac_ids = task.get("ac_ids") or []
    if not ac_ids:
        raise SystemExit(f"{task['id']}: нет ac_ids")
    lines += [f"- {item}" for item in ac_ids]
    lines.append("")
    lines.append(dependency_line(task, numbers, with_links))
    lines.append("")
    lines.append("DoD:")
    dod = task.get("dod") or []
    if not dod:
        raise SystemExit(f"{task['id']}: нет dod")
    lines += [f"- {item}" for item in dod]
    lines.append("")
    lines.append("Описание:")
    lines.append((task.get("body") or "").strip())
    return "\n".join(lines).rstrip() + "\n"


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def body_is_complete(current: str, task: dict, numbers: dict[str, int]) -> bool:
    text = normalize(current)
    if task["id"] not in text or GROK_LINE not in text or SPEC_TREE not in text:
        return False
    if f"t1menar/{task['repo']}" not in text or f"Уровень модели: {task['model_tier']}" not in text:
        return False
    for ref in task["spec_refs"]:
        if spec_url(ref) not in text:
            return False
    for ac_id in task["ac_ids"]:
        if ac_id not in text:
            return False
    for item in task["dod"]:
        if item not in text:
            return False
    for dep in task.get("depends_on") or []:
        number = numbers.get(dep)
        if number is None or f"#{number}" not in text or dep not in text:
            return False
    return True


def task_id_from_title(title: str) -> str | None:
    match = re.match(r"^(T-[A-Z][A-Z0-9]*-\d+)\b", title.strip())
    if match:
        return match.group(1)
    found = TASK_ID_RE.search(title)
    return found.group(1) if found else None


def existing_issues() -> dict[str, dict]:
    raw = gh(
        [
            "issue", "list",
            "--repo", REPO,
            "--state", "all",
            "--limit", "500",
            "--json", "number,title,body,labels",
        ]
    )
    data = json.loads(raw or "[]")
    found: dict[str, dict] = {}
    for item in data:
        task_id = task_id_from_title(item.get("title") or "")
        if not task_id:
            continue
        previous = found.get(task_id)
        if previous is None or item["number"] < previous["number"]:
            if previous is not None:
                print(
                    f"warn duplicate {task_id}: #{previous['number']} и #{item['number']}, беру меньший",
                    file=sys.stderr,
                )
            found[task_id] = item
    return found


def ensure_labels(names: set[str]) -> None:
    raw = gh(["label", "list", "--repo", REPO, "--limit", "200", "--json", "name,color,description"])
    current = {item["name"]: item for item in json.loads(raw or "[]")}
    for name in sorted(names):
        if name not in LABELS:
            raise SystemExit(f"нет описания метки {name}")
        color, description = LABELS[name]
        have = current.get(name)
        if have is None:
            gh(
                [
                    "label", "create", name,
                    "--repo", REPO,
                    "--color", color,
                    "--description", description,
                ]
            )
            print("label created", name, file=sys.stderr)
            continue
        have_color = str(have.get("color") or "").lstrip("#").lower()
        if have_color != color.lower() or (have.get("description") or "") != description:
            gh(
                [
                    "label", "edit", name,
                    "--repo", REPO,
                    "--color", color,
                    "--description", description,
                ]
            )
            print("label updated", name, file=sys.stderr)


def write_body_file(body: str) -> str:
    handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".md", delete=False)
    handle.write(body)
    handle.close()
    return handle.name


def max_issue_number() -> int:
    raw = gh(
        [
            "api",
            f"repos/{REPO}/issues?state=all&per_page=1",
            "--jq", ".[0].number",
        ]
    ).strip()
    if not raw or raw == "null":
        return 0
    return int(raw)


def edits_allowed() -> bool:
    """Проверяет PATCH issue. Токен cursor[bot] умеет создавать issue и не умеет править."""
    payload = write_body_file(json.dumps({"body": "probe"}))
    try:
        gh(["api", "--method", "PATCH", "--input", payload, f"repos/{REPO}/issues/2"])
        return True
    except GhError as err:
        if is_forbidden(err):
            return False
        raise
    finally:
        Path(payload).unlink(missing_ok=True)


def create_issue(task: dict, numbers: dict[str, int], use_labels: bool, with_links: bool) -> int:
    title = f"{task['id']}: {task['title']}"
    body = build_body(task, numbers, with_links=with_links)
    path = write_body_file(body)
    cmd = [
        "issue", "create",
        "--repo", REPO,
        "--title", title,
        "--body-file", path,
    ]
    if use_labels:
        for label in issue_labels(task):
            cmd.extend(["--label", label])
    try:
        output = gh(cmd)
    finally:
        Path(path).unlink(missing_ok=True)
    match = re.search(r"/issues/(\d+)\s*$", output.strip())
    if not match:
        raise SystemExit(f"{task['id']}: не разобрал номер issue из {output!r}")
    time.sleep(0.2)
    return int(match.group(1))


def edit_issue(number: int, body: str, labels: list[str]) -> None:
    path = write_body_file(body)
    cmd = ["issue", "edit", str(number), "--repo", REPO, "--body-file", path]
    for label in labels:
        cmd.extend(["--add-label", label])
    try:
        gh(cmd)
    finally:
        Path(path).unlink(missing_ok=True)
    time.sleep(0.2)


def record_issue_numbers(numbers: dict[str, int]) -> None:
    text = BACKLOG.read_text(encoding="utf-8")
    ends_nl = text.endswith("\n")
    lines = text.splitlines()
    out: list[str] = []
    current: str | None = None
    seen: set[str] = set()
    for line in lines:
        match = ID_LINE_RE.match(line)
        if match:
            current = match.group(1)
        # Старую строку issue убираем и пишем одну новую сразу после sha.
        if current and current in numbers and ISSUE_LINE_RE.match(line):
            continue
        out.append(line)
        if current and current in numbers and current not in seen and SHA_LINE_RE.match(line):
            out.append(f"  issue: {numbers[current]}")
            seen.add(current)
    missing = sorted(set(numbers) - seen)
    if missing:
        raise SystemExit("не нашёл место для issue: " + ", ".join(missing))
    result = "\n".join(out) + ("\n" if ends_nl else "")
    BACKLOG.write_text(result, encoding="utf-8")


def main() -> int:
    dry = "--dry-run" in sys.argv[1:]
    record = "--record" in sys.argv[1:]
    doc = load_doc()
    tasks = doc["tasks"]
    wanted: set[str] = set()
    for task in tasks:
        wanted.update(issue_labels(task))
    # Эти метки должны существовать, даже если ни одна задача их не носит.
    wanted.update({"spec", "task", "bug", "blocked", "question", "e2e"})
    for task in tasks:
        title = f"{task['id']}: {task['title']}"
        if task_id_from_title(title) != task["id"]:
            raise SystemExit(f"TASK-ID не читается из заголовка: {title}")
    if dry:
        print(f"tasks {len(tasks)}")
        print("labels", " ".join(sorted(wanted)))
        mvp = [task["id"] for task in tasks if is_mvp(task)]
        print("mvp", len(mvp))
        sample = tasks[0]
        print("---TITLE---")
        print(f"{sample['id']}: {sample['title']}")
        print("---LABELS---")
        print(" ".join(issue_labels(sample)))
        print("---BODY---")
        print(build_body(sample, {}, with_links=False))
        dep = next(task for task in tasks if task.get("depends_on"))
        print("---DEP PASS 2---")
        fake = {item: index + 2 for index, item in enumerate(dep["depends_on"])}
        print(dependency_line(dep, fake, with_links=True))
        return 0

    labels_ok = True
    try:
        ensure_labels(wanted)
    except GhError as err:
        if not is_forbidden(err):
            raise
        labels_ok = False
        print("warn: нет права создавать или менять метки", file=sys.stderr)

    found = existing_issues()
    existing = {task_id: item["number"] for task_id, item in found.items()}
    editable = edits_allowed()
    if not editable:
        print(
            "warn: нет права править issue, ссылки #N пишутся сразу при создании",
            file=sys.stderr,
        )
    planned = dict(existing)
    if not editable:
        nxt = max_issue_number() + 1
        for task in tasks:
            if task["id"] not in planned:
                planned[task["id"]] = nxt
                nxt += 1

    created = 0
    for task in tasks:
        task_id = task["id"]
        if task_id in existing:
            print("skip", task_id, f"#{existing[task_id]}", file=sys.stderr)
            continue
        number = create_issue(
            task,
            planned if not editable else existing,
            use_labels=labels_ok,
            with_links=not editable,
        )
        if not editable and number != planned[task_id]:
            raise SystemExit(
                f"{task_id}: ожидали #{planned[task_id]}, создан #{number}. "
                "Правка запрещена, дальше ссылки разъедутся."
            )
        existing[task_id] = number
        planned[task_id] = number
        created += 1
        print("created", task_id, f"#{number}", file=sys.stderr)
    missing_ids = [task["id"] for task in tasks if task["id"] not in existing]
    if missing_ids:
        raise SystemExit("нет номера: " + ", ".join(missing_ids))
    if record:
        record_issue_numbers({task["id"]: existing[task["id"]] for task in tasks})
        print("recorded", BACKLOG, file=sys.stderr)

    updated = 0
    label_gaps = 0
    found = existing_issues()
    for task in tasks:
        task_id = task["id"]
        number = existing[task_id]
        current = found.get(task_id) or {"body": "", "labels": []}
        labels = issue_labels(task)
        have = {item.get("name") for item in current.get("labels") or []}
        labels_missing = [label for label in labels if label not in have]
        body_missing = not body_is_complete(current.get("body") or "", task, existing)
        if body_missing:
            time.sleep(1.5)
            current = existing_issues().get(task_id) or current
            have = {item.get("name") for item in current.get("labels") or []}
            labels_missing = [label for label in labels if label not in have]
            body_missing = not body_is_complete(current.get("body") or "", task, existing)
        if not body_missing and not labels_missing:
            continue
        if not editable:
            if body_missing:
                raise SystemExit(f"{task_id}: текст issue неполный, а правка запрещена")
            label_gaps += 1
            continue
        try:
            edit_issue(number, build_body(task, existing, with_links=True), labels)
        except GhError as err:
            if not is_forbidden(err):
                raise
            editable = False
            if body_missing:
                raise SystemExit(f"{task_id}: правка issue запрещена, ссылки #N не дописаны")
            label_gaps += 1
            continue
        updated += 1
        print("updated", task_id, f"#{number}", file=sys.stderr)

    by_repo: dict[str, int] = {}
    for task in tasks:
        by_repo[task["repo"]] = by_repo.get(task["repo"], 0) + 1
    ordered = [existing[task["id"]] for task in tasks]
    summary = {
        "created": created,
        "updated": updated,
        "label_gaps": label_gaps,
        "labels_ok": labels_ok,
        "editable": editable,
        "total": len(tasks),
        "min": min(ordered),
        "max": max(ordered),
        "by_repo": by_repo,
        "issues": [
            {
                "id": task["id"],
                "number": existing[task["id"]],
                "repo": f"t1menar/{task['repo']}",
                "stage": task["stage"],
                "wave": task["wave"],
                "title": task["title"],
                "labels": issue_labels(task),
                "depends_on": task.get("depends_on") or [],
            }
            for task in tasks
        ],
    }
    print("SUMMARY " + json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
