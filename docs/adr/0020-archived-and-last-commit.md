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
4. Путь archived номер 1 отменяет шаг 2: `last_commit_at` берётся из `daas-meta.json`.

Признак archived, ровно один из четырёх путей:

1. Схема `repo_url` равна `file` или хост равен `demo.local`, и в корне клона есть `daas-meta.json`. Поля `archived` и `last_commit_at` берутся из файла, HTTP к API хостинга нет. Если `archived` в файле boolean, `archived_known=true`. Если ключа нет, `archived=false` и `archived_known=false`.
2. Хост ровно `github.com` и путь `/{owner}/{repo}`. Analyzer вызывает `GET https://api.github.com/repos/{owner}/{repo}` без токена. Ответ 200: `service.archived` равен полю `archived`, `archived_known=true`. Иной ответ: `archived=false`, `archived_known=false`, init не падает.
3. Хост ровно `gitlab.com`. Analyzer вызывает `GET https://gitlab.com/api/v4/projects/{url-encoded-path}` с заголовком `PRIVATE-TOKEN`, если есть токен тенанта или `DAAS_GIT_DEPLOY_TOKEN`. Ответ 200 обрабатывается как у GitHub. Нет токена или ответ не 200: `archived=false`, `archived_known=false`, init не падает.
4. Любой другой хост. HTTP за archived не выполняется: `archived=false`, `archived_known=false`.

Файл `daas-meta.json` читается только на пути 1. В целевых репозиториях GitHub и GitLab его нет. Пример:

```json
{"archived": false, "last_commit_at": "2026-12-01T00:00:00Z"}
```

Если файл подменил дату, `git log` для `last_commit_at` не используется.

Порог: `DAAS_STALE_AFTER_DAYS`, по умолчанию 90. Сравнение идёт с системными часами. В профиле test момент задаёт `DAAS_CLOCK_NOW`, порог не меняется ([0053-test-clock.md](0053-test-clock.md)). Значение пишется в колонки, GET его не вычисляет. Дизайн тот же: нет коммитов в целевую ветку дольше порога. Возраст не считается от момента анализа.

- `archived=true` и `archived_known=true`: `staleness=stale`, `staleness_reason=archived`, даже если коммит свежий.
- Иначе, если `last_commit_at` задан и старше порога: `staleness=stale`, `staleness_reason=no_commits`.
- Иначе: `staleness=fresh`, `staleness_reason` пустой.

Analyzer пишет эти колонки в конце подготовки git. Reaper core повторяет то же правило каждый свой цикл и выставляет `graph_node.stale` узла сервиса в true только при `staleness=stale`. Так узел приглушается и без нового коммита.

## Альтернативы

- Считать archived только через API и падать без него. Локальный стенд без GitHub тогда не инициализируется.
- Считать GitLab-ом любой хост кроме github.com. Корпоративный Gitea получил бы чужой API и ложный archived.
- Не показывать устаревание, пока нет API. Теряется требование приглушать старые репозитории, хотя дата коммита известна из git.

## Обоснование

Git всегда есть, раз clone уже нужен. API только уточняет флаг archived, который из git object не восстановить.

## Последствия

Ложный `archived=false` при недоступном API не приглушает узел по этому признаку. Приглушение по дате коммита всё равно работает.
