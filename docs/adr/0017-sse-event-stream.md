# ADR-0017. Формат SSE

- Статус: принято
- Дата: 2026-12-17
- Временное: нет
- Требует подтверждения архитектора: нет

## Контекст

UI обновляет граф и статус job без опроса. Событие должно переживать короткий обрыв вкладки.

## Решение

`GET /api/v1/events` на core. Заголовок ответа `Content-Type: text/event-stream`.

Query:

- `tenant_id` - необязательный UUID, оставляет события этого тенанта и события с пустым tenant;
- `service_id` - необязательный UUID.

Кадр события:

```text
id: 1042
event: job.started
data: {"event_id":1042,"event_type":"job.started","occurred_at":"2026-12-17T00:00:00Z","tenant_id":"...","service_id":"...","payload":{}}

```

`id` равен `outbox.id`. После подключения core шлёт одну строку `retry: 3000`.

Типы `event`:

| event | Когда |
| --- | --- |
| `job.queued` | job перешёл в queued |
| `job.started` | analyzer поставил running |
| `job.step.completed` | шаг стал succeeded или skipped |
| `job.waiting_llm` | шаг ждёт модель или мост |
| `job.succeeded` | job успешно закрыт |
| `job.failed` | job закрыт с ошибкой |
| `doc.section.updated` | записаны разделы |
| `graph.changed` | изменились узлы или набор интеграций |
| `index.completed` | индексатор закончил пачку |
| `resolver.stub.replaced` | заглушка заменена сервисом |
| `heartbeat` | каждые 15 с, без строки `id` |

`Last-Event-ID` - целое id. Core отдаёт строки с непустым `sse_event` и `id` больше указанного, затем держит соединение. Хранение 24 часа (`DAAS_SSE_RETENTION_HOURS`). Если id меньше минимального сохранённого sse-id, ответ 409 `EVENT_ID_EXPIRED`. Клиент делает полный refetch графа и продолжает без заголовка.

Heartbeat не двигает Last-Event-ID.

## Альтернативы

- WebSocket. Сложнее проксировать и восстанавливать, выигрыша для одностороннего потока нет.
- Короткий опрос раз в секунду. 500 узлов и лента job создают лишнюю нагрузку, постановка просит SSE.

## Обоснование

SSE проходит через Nginx как обычный GET при `proxy_buffering off`. Идентификатор из outbox не требует второй последовательности.

## Последствия

Nginx для `/api/v1/events` выставляет `proxy_buffering off` и `proxy_read_timeout 3600s`. Остальные location буферизацию не отключают.
