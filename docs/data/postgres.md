# PostgreSQL

PostgreSQL 16 - источник истины DaaS. Qdrant перестраивается из этих таблиц и не хранит фактов, которых нет в Postgres.

DDL: [postgres-ddl.sql](postgres-ddl.sql). Миграции в `daas-core` копируют этот файл один в один в `migrations/000001_init.up.sql`. Решение: [ADR-0016](../adr/0016-golang-migrate.md).

Роли создаёт compose до миграции, не этот файл: `CREATE ROLE` нельзя выполнить внутри транзакции golang-migrate. `GRANT` лежит в конце [postgres-ddl.sql](postgres-ddl.sql). CI перед файлом создаёт три роли без пароля.

| Роль | Кто | Права |
| --- | --- | --- |
| `daas_migrator` | процесс миграции core | DDL |
| `daas_core` | daas-core | DML всех таблиц |
| `daas_analyzer` | daas-analyzer | DML документов, интеграций, чанков, шагов и статусов job; без права менять ручные поля паспорта и deploy-токен |

Триггеры `reject_analyzer_manual_edit`, `reject_analyzer_tenant_secrets` и `reject_analyzer_job_insert` отклоняют такие правки даже при ошибке в коде анализатора (`42501`). Анализатор вставляет job только видов `index` и `resolve`. Ручную строку паспорта он не вставляет: `source` обязан быть `auto`.

## Организация и тенант

Одна организация, сид в DDL:

- `id` = `00000000-0000-4000-8000-000000000001`
- `slug` = `default`

CRUD организаций нет. См. [ADR-0027](../adr/0027-single-organization.md).

`tenant` делит данные. `deploy_token_ciphertext` хранит токен в формате из [ADR-0014](../adr/0014-deploy-token-encryption.md). API никогда не отдаёт ciphertext. Наружу только `deploy_token_set: true|false`.

## Сервис и паспорт

`service` - корень паспорта.

- `repo_url` это `https://` без пробелов или `file:///demo/...` без `..`.
- Имена `tenant.name` и `service.name` уникальны только среди строк с `deleted_at IS NULL`: индексы `tenant_name_active_uidx` и `service_name_active_uidx`. Удалённый сервис в той же транзакции теряет строки `service_alias`.
- `repo_path` - подкаталог монорепо, пустая строка значит корень. Запрещены `..` и префикс `./`.
- `target_branch` пустой, пока анализатор не резолвил default branch. `target_branch_source`: `explicit` (пользователь задал ветку) или `default`.
- `archived` и `archived_known` заполняет анализатор. Пока API провайдера недоступен, `archived=false` и `archived_known=false`. Дата последнего коммита - `last_commit_at`.
- `last_documented_sha` меняется только после успешной транзакции документации. При сбое остаётся прежний sha.
- `staleness`: `fresh` или `stale`. Причина в `staleness_reason` (`archived` или `no_commits`).

Связанные таблицы паспорта:

| Таблица | Содержимое |
| --- | --- |
| `service_alias` | дополнительные алиасы, уникальны в паре `(tenant_id, alias)`, не глобально |
| `service_stack` | имя и версия технологии |
| `service_database` | движок, имя БД, описание |
| `service_broker_resource` | очередь или топик |
| `service_log_group` | группа логов, `source` = `manual` или `auto` |
| `service_link` | ссылка, `source` и `kind` |
| `service_key_env` | имя переменной и описание, без значения. Уникальность `(service_id, name)` без `source`. Auto-вставка при занятом имени делает `ON CONFLICT DO NOTHING` и не затирает manual |
| `fingerprint` | enum `fingerprint_kind`: `http_host`, `grpc_service`, `topic`, `db` |

Ручные строки (`source=manual`) создаются формой «добавить сервис» и правкой в админке. Анализатор пишет только `source=auto` и не обновляет ручные. См. [ADR-0022](../adr/0022-manual-passport-fields.md) и [ADR-0031](../adr/0031-no-secret-env-values.md).

## Документация

`doc_section` - текущий Markdown раздела. `body_hash` - SHA-256 UTF-8 тела, 64 hex-символа. Длина тела не больше 20 000 символов. `slug` уникален в сервисе.

`doc_section_version` - снимок при каждой записи. `source`: `init`, `update`, `reanalyze`, `diagnose`. История в UI группируется по `commit_sha`.

`source_ref` - файл и строки, на которые опирается раздел. Путь относителен `repo_path`. Анализатор проверяет, что файл существует в клоне этого sha, до коммита транзакции.

## Контракты и интеграции

`api_contract.spec` - JSONB спецификации OpenAPI, proto-описания (JSON-проекция) или AsyncAPI.

`api_operation` - одна операция: `method` + `path_or_name`. Для HTTP method это глагол, для gRPC method это `Package.Service/Method`, для брокера method это `publish` или `consume`.

`integration` - одна связь:

- `kind`: `http`, `grpc`, `broker`, `db`
- `direction`: у брокера `out` (producer) или `in` (consumer). У остальных kind всегда `out`. Ребро брокера идёт от `out` к `in`
- `sync_mode`: `sync` или `async`
- `confidence`: `high`, `medium`, `low`
- `peer_confirmed` - вторую сторону описал тот же контракт или тот же отпечаток
- `active=false` - связь снята следующим успешным анализом, строка остаётся

Ребро графа в API не хранится отдельной таблицей. Его собирает core: группа активных интеграций между парой узлов. См. [модуль graph](../specs/daas-core/graph.md).

`graph_node`:

- `service` - один узел на сервис
- `database` - узел БД, `owner_service_id` указывает владельца, UI кладёт его рядом с сервисом
- `broker` - узел брокера только если брокер сам является системой без сервиса-владельца темы; обычная тема сервиса узлом брокера не становится
- `stub` - неизвестная цель или неоднозначный алиас. `stub_key` уникален. Обычная подпись `не инициализирован`. Если `ambiguous=true`, подпись `неоднозначно`, а строки `graph_node_candidate` перечисляют сервисы-кандидаты. `tenant_id` у stub пустой.

Удаление сервиса не стирает чужие интеграции: `target_service_id` становится NULL, резолвер ставит stub. См. [ADR-0023](../adr/0023-admin-mutations.md).

## Чанки

`doc_chunk.id` - детерминированный UUIDv5, алгоритм в [ADR-0015](../adr/0015-chunk-id-format.md). `stable_key` не включает хеш текста: смена текста обновляет ту же точку. `embedding_source`: `bge_m3` или `det_v1`. Смешивать источники в одной коллекции Qdrant нельзя.

Форма строки проверяется `doc_chunk_shape_chk`:

- `kind=doc`: `section_id` задан, `path` пустой, строк нет;
- `kind=code`: `section_id` пустой, `path` не пустой, `end_line >= start_line >= 1`.

## Jobs, идемпотентность, шаги

`job.kind`: `init`, `update`, `index`, `resolve`, `reanalyze`, `diagnose`.

`job.status`: `batching`, `queued`, `running`, `waiting_llm`, `succeeded`, `failed`, `cancelled`.

Ограничения частичных индексов:

- не больше одного `update` в статусе `batching` на сервис;
- не больше одного `update` в статусах `queued`, `running`, `waiting_llm` на сервис;
- не больше одного активного job прочих видов на пару (service, kind).

`batching` может существовать одновременно с активным `update`: это следующее окно, пока текущее обновление не завершено.

Колонки job, которых нет в статусе:

- `last_input_at` - время последнего принятого sha, только пока `update` в `batching`. `heartbeat_at` для этого не используется: его пишет воркер у `running` и `waiting_llm`.
- `diff_gzip` - сырой gzip diff, не больше 1 048 576 байт. Пишется, только если `force_full_reanalysis=false`. Иначе NULL, анализатор считает diff через git.
- `diagnose_report` - JSON схемы `diagnostic` у успешного job `diagnose`, иначе NULL. В `job_step` отчёт не кладётся.
- `rerun_requested` - для `resolve`: если активный resolve уже есть, вторая строка не создаётся, флаг ставится в true. Резолвер перед `succeeded` сбрасывает флаг и проходит список ещё раз.

`job_commit` первичный ключ `(service_id, sha)`. Повторный приём того же sha находит прежний job и возвращает его. Это идемпотентность `(service, sha)`.

`job_file` - статусы файлов, которые прислал CI: `added`, `modified`, `deleted`, `renamed`. Пара `(job_id, path)` уникальна. Diff целиком в эту таблицу не пишется.

`job_step` - чекпоинт шага инициализации. Уникальность `(job_id, step_code)`. Пока `status=succeeded` и `input_hash` совпал, анализатор не вызывает LLM повторно.

`token_usage` - сумма токенов job. Если провайдер не прислал usage, анализатор пишет оценку `ceil(chars/4)` и помечает её в `output.usage_estimated=true` шага.

## Outbox, inbox, DLQ

`outbox` пишут core и analyzer в той же транзакции, что и изменение данных. Одна строка - либо брокер, либо SSE, не оба сразу. Каталог payload: [../contracts/events.md](../contracts/events.md). См. [ADR-0010](../adr/0010-outbox-ownership.md) и [ADR-0040](../adr/0040-job-and-outbox-columns.md).

Брокерная строка: `routing_key` задан, `sse_event` пуст, `exchange` равен `daas.jobs`, `daas.retry` или `daas.dlx`, `state=pending`. После INSERT триггер шлёт `NOTIFY outbox`. Диспетчер публикует и ставит `published`.

SSE-строка: `sse_event` задан, `routing_key` и `exchange` пусты, `state=published` уже при INSERT. В брокер она не идёт. `Last-Event-ID` равен `outbox.id`.

Повтор доставки job: `exchange=daas.retry`, `routing_key` равен исходному ключу (`job.init` и остальные, не `dlq.job`), `expiration_ms` одно из 10000, 30000, 120000, 600000, payload - исходное сообщение без конверта. Очередь `q.retry` dead-letter-ит его в `daas.jobs` с тем же ключом. Число 1800000 относится только к `consumer_timeout`, не к паузе retry.

`consumer_inbox` - идемпотентность потребителя, ключ `(consumer, message_id)`.

`dlq_message` - строка, которую core сохраняет, прочитав очередь `q.dlq`. Админка читает таблицу, а не RabbitMQ.

## Кто какие колонки пишет

| Данные | Писатель |
| --- | --- |
| tenant, имя, токен, удаление | core |
| service: имя, repo, ручные поля, удаление | core |
| service: ветка после резолва, archived, last_commit_at, staleness, last_documented_sha | analyzer в транзакции шага |
| stack, database, broker, auto links, auto log groups, auto key env, fingerprints | analyzer |
| doc_section, versions, source_ref, contracts, operations | analyzer |
| integration, graph_node | analyzer создаёт факты, core-резолвер выставляет target и stub |
| job приём и статусы очереди | core создаёт, оба обновляют статус по правилам ниже |
| job_step.output | analyzer |
| outbox | оба |
| doc_chunk | analyzer |
| dlq_message | core |

Переходы `job.status`, которые разрешены:

| Из | В | Кто |
| --- | --- | --- |
| batching | queued | core, вместе с outbox |
| queued | running | analyzer, в начале обработки |
| running | waiting_llm | analyzer, перед ожиданием bridge или длинного вызова |
| waiting_llm | running | analyzer, когда ответ получен |
| running | succeeded | analyzer, в транзакции результата |
| running | failed | analyzer или core-reaper после исчерпания попыток |
| queued | failed | core, если публикация outbox исчерпала попытки |
| failed | queued | core, ручной retry, `attempt+1` |
| batching или queued | cancelled | core, операция cancel |

Перехода из `running` или `waiting_llm` в `cancelled` нет. Это [ADR-0023](../adr/0023-admin-mutations.md). Воркер в начале обработки всё равно выходит, если статус уже `cancelled`: гонка с cancel из `queued`.

Других переходов нет.

## Транзакция обновления документации

Одна транзакция анализатора:

1. блокировка `service` строкой `SELECT ... FOR UPDATE`;
2. вставка версий и обновление `doc_section`;
3. замена `source_ref` затронутых разделов;
4. обновление `last_documented_sha`, только если новый sha является head job;
5. upsert `doc_chunk` изменённых чанков и `active=false` у пропавших;
6. вставка job `kind=index` и брокерной строки `routing_key=job.index` с массивами upsert и delete;
7. вставка SSE-строки `doc.section.updated`.

Коммит один. Диспетчер публикует outbox после коммита. Если транзакция откатилась, в RabbitMQ ничего не уходит.
