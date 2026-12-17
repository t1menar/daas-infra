# SSE

`GET /api/v1/events`. Формат кадров: [../../adr/0017-sse-event-stream.md](../../adr/0017-sse-event-stream.md). Имена и payload: [../../contracts/events.md](../../contracts/events.md). В поток попадают строки с `sse_event`, брокерные строки не попадают.

Порядок handler:

1. Если заголовок `Last-Event-ID` не пуст, распарсить целое. Если меньше минимального `outbox.id` среди строк с `sse_event`, ответ 409 `EVENT_ID_EXPIRED` обычным JSON, не потоком.
2. Выставить `Content-Type: text/event-stream`, `Cache-Control: no-cache`, `X-Accel-Buffering: no`.
3. Записать `retry: 3000`.
4. Выбрать строки с `sse_event` и id больше курсора, с фильтром tenant и service, если они заданы. Писать кадры по порядку id.
5. Держать соединение. Раз в секунду дочитывать новые id. Раз в `DAAS_SSE_HEARTBEAT_SEC` писать событие `heartbeat` без строки `id`.
6. Обрыв клиента завершает handler без ошибки в логе уровня error.

Очистка: use case `SweepPublishedOnce` удаляет строки `outbox` с непустым `sse_event` и `created_at` старше `DAAS_SSE_RETENTION_HOURS`. Его вызывает цикл раз в `DAAS_SSE_CLEAN_INTERVAL_SEC` секунд, по умолчанию 3600. Тест вызывает use case напрямую и час не ждёт. Брокерные строки со `state=pending` не удалять. Опубликованные брокерные строки старше того же срока тоже удалять: повторная доставка из таблицы не делается.

Payload `data` всегда объект с полями `event_id`, `event_type`, `occurred_at`, `tenant_id`, `service_id`, `payload`.

AC: AC-CORE-017, AC-CORE-018.
