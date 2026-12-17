# Ops, DLQ и reaper

Допустимые мутации перечислены в [../../adr/0023-admin-mutations.md](../../adr/0023-admin-mutations.md) и закрыты OpenAPI. Других пишущих ручек нет.

## Retry job

Только `failed`. В транзакции: `status=queued`, `attempt+1`, очистить `error_code`, outbox `exchange=daas.jobs` и `routing_key` вида `job.{kind}`. Пауза `daas.retry` здесь не ставится. Если `attempt` уже 5, `JOB_NOT_RETRYABLE`.

## Reanalyze

Новый job `reanalyze` в `queued` и outbox `job.reanalyze`. Если активный reanalyze уже есть, `CONFLICT`.

## Diagnose

Новый job `diagnose`. Активный дубль - `CONFLICT`.

## Cancel

Только `batching` и `queued`. Статус `cancelled`. Строки `job_commit` этого job удаляются, чтобы те же sha можно было прислать снова. Опубликованное сообщение воркер игнорирует, если статус уже `cancelled`: проверяет в начале обработки.

## DLQ

Воркер core читает `q.dlq`, пишет `dlq_message` со статусом `open`, подтверждает брокер. Повторная доставка того же payload не создаёт вторую строку. Ключ идемпотентности - hex SHA-256 канонического JSON payload, хранится в `consumer_inbox.message_id` потребителя `dlq-ingest`. Канонический JSON: UTF-8, ключи объектов отсортированы на всех уровнях, порядок массивов сохранён, разделители `,` и `:` без пробелов.

`retry` публикует исходное сообщение в `daas.jobs` с routing key из строки и ставит статус `retried`. `discard` только меняет статус, в брокер не пишет. Повторный retry или discard не из `open` - `CONFLICT`.

## Reaper

Раз в `DAAS_JOB_REAPER_INTERVAL_SEC`. Job `running` или `waiting_llm` с `heartbeat_at` старше `DAAS_JOB_STALE_AFTER_SEC`:

- `attempt < 5`: статус `queued`, `attempt+1`, outbox в `daas.retry` с исходным routing key и паузой из [ADR-0005](../../adr/0005-rabbitmq-broker.md);
- иначе `failed`, код `JOB_STALE`, outbox `dlq.job`. Строку `dlq_message` создаёт потребитель `q.dlq`, не этот цикл.

Правило ack до долгой работы: [../../adr/0028-rabbit-ack-and-reaper.md](../../adr/0028-rabbit-ack-and-reaper.md).

## Устаревание

Правило колонок: [ADR-0020](../../adr/0020-archived-and-last-commit.md). Analyzer пишет их при подготовке git. Тот же расчёт повторяет reaper в каждом своём цикле и ставит `graph_node.stale` узла сервиса равным (`staleness=stale`). Момент сравнения: системные часы, а при `DAAS_PROFILE=test` значение `DAAS_CLOCK_NOW` ([ADR-0053](../../adr/0053-test-clock.md)). GET паспорта порог не вычисляет.

AC: AC-CORE-019, AC-CORE-020, AC-CORE-021, AC-CORE-022, AC-CORE-026, AC-CORE-027, AC-CORE-032.
