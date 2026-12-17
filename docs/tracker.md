# Трекер

Issues задач создаются после тега `spec-v1.0` скриптом [../scripts/create-issues.py](../scripts/create-issues.py). До этого их нет.

Cloud agent не двигает статус в [backlog.md](backlog.md). Это делает бот-участник после мёрджа.

## Метки

| Метка | Цвет | Смысл |
| --- | --- | --- |
| spec | 1D76DB | изменение спеки |
| task | 0E8A16 | задача бэклога |
| bug | D73A4A | дефект против AC |
| blocked | B60205 | работу нельзя продолжать |
| question | FBCA04 | вопрос к решению |
| svc:core | 5319E7 | daas-core |
| svc:analyzer | F9D0C4 | daas-analyzer |
| svc:frontend | C5DEF5 | daas-frontend |
| svc:ci-runner | BFD4F2 | daas-ci-runner |
| svc:mcp | D4C5F9 | daas-mcp |
| svc:infra | C2E0C6 | daas-infra |

Описания совпадают со смыслом в таблице. Создать их можно так, если у токена есть право на метки:

```bash
gh label create spec --description "Изменение спеки" --color 1D76DB
gh label create task --description "Задача бэклога" --color 0E8A16
gh label create bug --description "Дефект против критерия приёмки" --color D73A4A
gh label create blocked --description "Работу нельзя продолжать" --color B60205
gh label create question --description "Вопрос к решению" --color FBCA04
gh label create svc:core --description "Репозиторий daas-core" --color 5319E7
gh label create svc:analyzer --description "Репозиторий daas-analyzer" --color F9D0C4
gh label create svc:frontend --description "Репозиторий daas-frontend" --color C5DEF5
gh label create svc:ci-runner --description "Репозиторий daas-ci-runner" --color BFD4F2
gh label create svc:mcp --description "Репозиторий daas-mcp" --color D4C5F9
gh label create svc:infra --description "Репозиторий daas-infra" --color C2E0C6
```

Скрипт `scripts/create-issues.py` создаёт недостающие метки из таблицы и метки сервисов `core`, `analyzer`, `frontend`, `ci-runner`, `mcp`, `infra`, `e2e`. Метка `mvp` ставится только если у задачи в `backlog.yaml` есть признак MVP-среза. Повторный запуск не падает, если метка уже есть, и не создаёт второй issue с тем же TASK-ID в заголовке. Те же метки можно завести вручную:

## Шаблоны

- [.github/ISSUE_TEMPLATE/spec.yml](../.github/ISSUE_TEMPLATE/spec.yml)
- [.github/ISSUE_TEMPLATE/task.yml](../.github/ISSUE_TEMPLATE/task.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](../.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/question.yml](../.github/ISSUE_TEMPLATE/question.yml)
- [.github/pull_request_template.md](../.github/pull_request_template.md)

## Дефекты

Severity дефекта пишется строкой `severity: critical|major|minor|trivial` в теле issue. Метки остаются `bug` и `svc:*`. Отдельных меток severity нет.
