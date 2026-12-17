# ADR-0020. Archived и дата последнего коммита

- Статус: принято
- Дата: 2026-12-17
- Временное: нет
- Требует подтверждения архитектора: нет

## Контекст

Узел приглушается, если репозиторий archived или в целевой ветке давно нет коммитов. GitLab API может отсутствовать: сейчас стенд на GitHub и на локальных репозиториях.

## Решение

Дата коммита:

1. `git ls-remote` по целевой ветке даёт sha.
2. После shallow clone `git log -1 --format=%cI <branch>` даёт `last_commit_at`.
3. Если ls-remote не вернул ветку, job падает с `GIT_BRANCH_NOT_FOUND`, дата не выдумывается.

Признак archived:

1. Если хост `github.com` и путь вида `/{owner}/{repo}`, analyzer вызывает `GET https://api.github.com/repos/{owner}/{repo}`. Поле `archived` пишется в `service.archived`, `archived_known=true`. Без токена запрос анонимный. Ответ 403 или 404 не роняет init: `archived=false`, `archived_known=false`.
2. Если хост похож на GitLab (`gitlab.com` или путь содержит `/api/v4` не используется; хост не github), analyzer вызывает `GET {scheme}://{host}/api/v4/projects/{url-encoded-path}` с токеном тенанта или `DAAS_GIT_DEPLOY_TOKEN`, если он есть. Поле `archived` обрабатывается так же. Нет токена или ошибка HTTP: `archived_known=false`, init не падает.
3. Иных провайдеров нет. Для них `archived_known=false`.

Эмулятор и демо не ходят в интернет за этим признаком, если в корне репозитория есть `daas-meta.json`:

```json
{"archived": false, "last_commit_at": "2026-12-01T00:00:00Z"}
```

Если файл есть, его поля заменяют и API, и `git log` для этих двух значений. В проде целевых сервисов этого файла нет. Его читает только analyzer, когда `repo_url` указывает на локальный путь `file://` или на хост `demo.local`.

Порог устаревания: `DAAS_STALE_AFTER_DAYS` по умолчанию 90. `staleness=stale`, если `archived` и `archived_known`, либо если `last_commit_at` старше порога. Причина: `archived` или `no_commits`.

## Альтернативы

- Считать archived только через API и падать без него. Локальный стенд без GitHub тогда не инициализируется.
- Не показывать устаревание, пока нет API. Теряется требование приглушать старые репозитории, хотя дата коммита известна из git.

## Обоснование

Git всегда есть, раз clone уже нужен. API только уточняет флаг archived, который из git object не восстановить.

## Последствия

Ложный `archived=false` при недоступном API не приглушает узел по этому признаку. Приглушение по дате коммита всё равно работает.
