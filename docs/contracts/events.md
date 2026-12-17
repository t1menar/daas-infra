# События outbox

Таблица `outbox`: [../data/postgres.md](../data/postgres.md). Одна строка несёт либо брокер, либо SSE.

Брокерный payload совпадает со схемой AsyncAPI того же `routing_key`. SSE-поле `data` собирает core:

```json
{"event_id": 1042, "event_type": "job.started", "occurred_at": "2026-12-17T00:00:00Z", "tenant_id": "...", "service_id": "...", "payload": {}}
```

`event_id` равен `outbox.id`. `event_type` равен `sse_event`. `occurred_at` равен `created_at` в UTC. Внутренний `payload` равен колонке `payload` SSE-строки.

## Брокер

| routing_key | exchange | Схема AsyncAPI | Кто вставляет |
| --- | --- | --- | --- |
| `job.init` | `daas.jobs` | `InitJob` | core при создании сервиса |
| `job.update` | `daas.jobs` | `UpdateJob` | core при закрытии окна |
| `job.reanalyze` | `daas.jobs` | `ReanalyzeJob` | core |
| `job.diagnose` | `daas.jobs` | `DiagnoseJob` | core |
| `job.index` | `daas.jobs` | `IndexJob` | analyzer вместе с job `kind=index` |
| `job.resolve` | `daas.jobs` | `ResolveJob` | analyzer, если активного resolve нет |
| `job.init` и остальные ключи команд, кроме `dlq.job` | `daas.retry` | тот же payload, что у исходной команды | analyzer после временной ошибки, либо core-reaper если процесс умер после ack |
| `dlq.job` | `daas.dlx` | `DlqEnvelope` | analyzer при постоянной ошибке или пятой временной, либо core-reaper при JOB_STALE |

Попытка 1 не ждёт. Пауза перед попыткой 2, 3, 4 и 5: 10000, 30000, 120000 и 600000 мс. После пятой неудачи в retry ничего не кладётся, пишется `dlq.job`. Других значений `expiration_ms` CHECK не принимает.

`job_id` в `IndexJob` и `ResolveJob` - id строки job этого kind, не id init или update.

Если активный resolve уже есть, analyzer ставит ему `rerun_requested=true` и строку outbox не добавляет.

## SSE

Строка вставляется с `state=published`. Иначе CHECK её отвергает.

| sse_event | payload |
| --- | --- |
| `job.queued` | `{"job_id","kind"}` |
| `job.started` | `{"job_id","kind"}` |
| `job.step.completed` | `{"job_id","step_code","status"}`, status `succeeded` или `skipped` |
| `job.waiting_llm` | `{"job_id","step_code"}` |
| `job.succeeded` | `{"job_id","kind","head_sha"}`, `head_sha` может быть null |
| `job.failed` | `{"job_id","kind","error_code"}` |
| `doc.section.updated` | `{"slugs":["overview"]}` |
| `graph.changed` | `{"service_id"}` |
| `index.completed` | `{"job_id","upserted","deleted"}`, числа |
| `resolver.stub.replaced` | `{"stub_key","service_id"}` |

`heartbeat` в таблицу не пишется. Его шлёт handler SSE.

Создание сервиса в одной транзакции пишет две строки: брокер `job.init` и SSE `job.queued`. Закрытие батча пишет брокер `job.update` и SSE `job.queued`.
