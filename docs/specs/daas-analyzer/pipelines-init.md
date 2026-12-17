# Инициализация

Сообщение `job.init`. Воркер: [../../adr/0028-rabbit-ack-and-reaper.md](../../adr/0028-rabbit-ack-and-reaper.md).

## Подготовка git

1. Если job `cancelled`, выйти без ошибки.
2. `GET http://core:8080/internal/tenants/{tenantId}/git-credential`. Если `token` не null, он идёт в clone. Если `token` null, берётся `DAAS_GIT_DEPLOY_TOKEN`, иначе clone без кредов. Ответ не `200` clone не начинает и env-токен не подставляет: `500` `TOKEN_DECRYPT_FAILED`, таймаут и обрыв соединения это временный `GIT_CREDENTIAL`, `404` это постоянный `GIT_CREDENTIAL`. Ключей шифрования у analyzer нет. Токен передаётся скриптом `GIT_ASKPASS`, URL его не содержит.
3. `git ls-remote --symref`. При `target_branch_source=default` и пустой ветке записать имя ветки из HEAD. Source не менять.
4. Shallow clone глубины 1 в `/tmp/daas/{job_id}`. Каталог удаляется в `finally`. Если для update задан `base_sha` и его нет в клоне, до пяти раз `git fetch --deepen=200`, затем один `git fetch --unshallow`. После этого `base_sha` всё ещё отсутствует - `GIT_CLONE`.
5. Дата коммита и archived: [../../adr/0020-archived-and-last-commit.md](../../adr/0020-archived-and-last-commit.md).
6. `staleness` по `DAAS_STALE_AFTER_DAYS`. Момент сравнения берётся из `DAAS_CLOCK_NOW`, если `DAAS_PROFILE=test` и переменная задана. Иначе это системные часы. [ADR-0053](../../adr/0053-test-clock.md).

Ошибка clone классифицируется по [errors.md](errors.md), шаг дальше не идёт. Таймаут и обрыв соединения временные. `GIT_AUTH`, `GIT_BRANCH_NOT_FOUND` и `GIT_CLONE` после исчерпания deepen постоянные. Sha документации не меняется.

## Шаги

Порядок фиксирован. Следующий шаг не начинается, пока предыдущий не `succeeded`.

| Код | Промпт | Схема | Потолок токенов |
| --- | --- | --- | --- |
| `project_map` | [../../analyzer/prompts/project-map.md](../../analyzer/prompts/project-map.md) | `project_map` | 80000 |
| `modules` | [../../analyzer/prompts/modules.md](../../analyzer/prompts/modules.md) | `modules` | 120000 |
| `api` | [../../analyzer/prompts/api.md](../../analyzer/prompts/api.md) | `api` | 150000 |
| `integrations` | [../../analyzer/prompts/integrations.md](../../analyzer/prompts/integrations.md) | `integrations` | 150000 |
| `documentation` | [../../analyzer/prompts/documentation.md](../../analyzer/prompts/documentation.md) | `documentation` | 350000 |
| `chunks` | [../../analyzer/prompts/chunks.md](../../analyzer/prompts/chunks.md) | `chunks` | 100000 |

Общий потолок job: `DAAS_INIT_TOKEN_BUDGET` = 1000000.

Если `job_step` уже `succeeded` и `input_hash` равен SHA-256 канонического входа шага, LLM не вызывается.

`input_hash` шага включает sha коммита и имя схемы. Смена коммита при реанализе инвалидирует чекпоинт.

После успешной схемы воркер пишет таблицы:

- `project_map` обновляет description, если оно было пустым, и stack (delete auto stack отсутствует: stack переписывается целиком, он всегда auto);
- `modules` не имеют отдельной таблицы: JSON чекпоинта достаточен, в паспорт не дублируется;
- `api` пишет `api_operation` и сырой текст контракта в `api_contract`, если файл распарсился;
- `integrations` пишет fingerprints, databases, brokers, key_env auto и integrations. Поле `role=producer` сохраняется как `direction=out`, `role=consumer` как `direction=in`. Без role у не-брокера пишется `out`. Значение fingerprint пишется с kind `http_host`, `grpc_service`, `topic` или `db` по kind интеграции. `confidence` берётся из `confidence_hint`. В той же транзакции analyzer создаёт `graph_node` `kind=service` для этого сервиса, если его ещё нет, и по одному `kind=database` на каждую БД: `owner_service_id` равен сервису, `label` равен `{name} db`, `tenant_id` равен тенанту сервиса. Узел `kind=database` этого сервиса, чьего имени нет в ответе, удаляется. Перед удалением интеграции с его `target_node_id` получают `target_node_id` NULL. Для интеграции `kind=db` `target_node_id` указывает на узел этой БД, `target_service_id` пустой. То же правило действует при повторном шаге из update. Резолвер затем применяет [ADR-0030](../../adr/0030-confidence-ui-mapping.md) к целям-сервисам и не поднимает `low` до `high` только из-за того, что цель нашлась;
- `documentation` пишет разделы и версии `source=init`, проверяет кириллицу и файлы, см. [errors.md](errors.md). Синтаксис Mermaid анализатор не отклоняет: блок сохраняется как есть, ошибку парсера показывает UI;
- `chunks` режет текст по [../../adr/0032-chunk-step-offsets.md](../../adr/0032-chunk-step-offsets.md), пишет `doc_chunk`, job `kind=index` и брокерную строку `job.index`.

В конце успешного шестого шага, в той же транзакции: `last_documented_sha` = HEAD, job init `succeeded`, SSE `job.succeeded`, и job `kind=resolve` с `service_id` этого сервиса, если активного resolve нет. Если активный resolve есть, ему ставится `rerun_requested=true`. Область job: два шага из [graph.md](../daas-core/graph.md), исходящие интеграции и чужие заглушки по отпечатку, алиасу или ключу `topic:T`.

Полный реанализ использует этот же пайплайн. Версии разделов получают `source=reanalyze`. Старые разделы, которых нет в новом ответе, удаляются вместе с чанками.

AC: AC-ANALYZER-001, AC-ANALYZER-002, AC-ANALYZER-003, AC-ANALYZER-004, AC-ANALYZER-005, AC-ANALYZER-006, AC-ANALYZER-020.
