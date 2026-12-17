# Каталог и паспорт

Use case лежат в `internal/identity` и `internal/catalog`. Контракт: [../../contracts/openapi/daas-core.yaml](../../contracts/openapi/daas-core.yaml). Таблицы: [../../data/postgres.md](../../data/postgres.md).

## CreateTenant

Вход: `name`, необязательный `deploy_token`.

1. `trim` имени. Пустое имя - `VALIDATION_ERROR`.
2. Вставить `tenant` с `org_id` организации `default`. Конфликт уникальности - `CONFLICT`.
3. Если токен после trim не пуст, зашифровать [crypto.md](crypto.md) и записать ciphertext.
4. Ответ 201, `deploy_token_set` равен true только если ciphertext записан.

## CreateService

Вход: тело `ServiceCreate`.

1. Проверить, что тенант жив.
2. `repo_url` обязан быть `https://` без пробелов или `file:///demo/...`. Pattern OpenAPI это проверяет и компилируется в Go RE2. Подстроку `..` pattern не запрещает: core отклоняет её до записи, ответ `400 VALIDATION_ERROR`, `details.field=repo_url`, как CHECK `repo_url !~ '\.\.'`. `repo_path` не содержит `..`.
3. В этом тенанте алиас не совпадает с именем или алиасом другого сервиса. Иначе `409 CONFLICT`, `details.field=aliases`. Тот же алиас в другом тенанте допустим. В `service_alias` пишется `tenant_id` сервиса.
4. Пустой `target_branch` сохраняется пустым, `target_branch_source=default`. Непустой сохраняется как есть, source `explicit`.
5. В одной транзакции: сервис, manual-строки ссылок, логов и env, job `init` со статусом `queued`, брокерная строка `job.init` и отдельная SSE-строка `job.queued`. Форма строк: [../../contracts/events.md](../../contracts/events.md).
6. Ответ 202, схема `ServiceAccepted`.

Ручные массивы пишутся с `source=manual`. Пустой массив не создаёт строк.

## PatchService

Поля, которых нет в JSON, не меняются. Переданный `log_groups` заменяет все manual-группы сервиса и не трогает auto. Так же `links` и `key_env`. `aliases` заменяет набор целиком. `target_branch` непустой переводит source в `explicit`.

Patch не ставит job. Полный реанализ после смены ветки - отдельный вызов.

## DeleteService

`deleted_at=now()`. В той же транзакции удаляются строки `service_alias` этого сервиса, чтобы имя алиаса можно было занять снова. Узел сервиса удаляется. Интеграции, где сервис был целью, получают `target_service_id=NULL`. В той же транзакции создаётся outbox `job.resolve` для каждого сервиса-источника таких интеграций. Резолвер поставит stub. Ответ 204. Повторный DELETE - `SERVICE_NOT_FOUND`.

## Паспорт

`GET /passport` собирает сервис, стек, БД, брокеры, обе source ссылок, логов и env. Значений env в ответе нет.

AC: AC-CORE-001, AC-CORE-003, AC-CORE-004, AC-CORE-005, AC-CORE-012, AC-CORE-029, AC-CORE-036.
