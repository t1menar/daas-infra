# Протокол llm-bridge

OpenAPI: [../../contracts/openapi/llm-bridge.yaml](../../contracts/openapi/llm-bridge.yaml).

## Файл запроса

`inbox/{id}.json` после записи через `{id}.json.tmp` и rename:

```json
{
  "id": "8f1b0c3e-6a2d-4e5f-9c1a-0b7d6e5f4a31",
  "role": "ANALYSIS",
  "model": "anthropic/claude-sonnet-5",
  "messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}],
  "response_format": {"type": "json_schema", "json_schema": {"name": "project_map", "strict": true, "schema": {}}},
  "schema_name": "project_map",
  "deadline": "2026-12-17T00:15:00Z",
  "created_at": "2026-12-17T00:00:00Z"
}
```

`role` приходит заголовком `X-Daas-Model-Role`. `schema_name` берётся из `response_format.json_schema.name`.

## Файл ответа

`outbox/{id}.json`:

```json
{
  "id": "8f1b0c3e-6a2d-4e5f-9c1a-0b7d6e5f4a31",
  "ok": true,
  "content": "{\"name\":\"checkout\",\"description_ru\":\"Сервис заказа.\"}",
  "error": null,
  "answered_at": "2026-12-17T00:05:00Z"
}
```

`content` - строка, внутри JSON по схеме. Мост парсит строку и валидирует. Невалидное содержимое не переносится в outbox: файл ответа отвергается, inbox остаётся, клиенту HTTP бота возвращается 422 `BRIDGE_SCHEMA`.

Первый валидный ответ побеждает. Повтор с тем же content - 200 и `idempotent_replay=true`. Другой content - 409 `BRIDGE_ANSWER_CONFLICT`.

После успеха запрос переносится в `archive/requests`, ответ в `archive/responses`.

Просрочка без ответа: запрос в `archive/expired`, клиенту chat 504 `BRIDGE_DEADLINE`. Поздний ответ - 409 `BRIDGE_DEADLINE`.

Фон проверки просрочки - раз в 2 секунды. Опрос inbox ожидающим HTTP - раз в `DAAS_BRIDGE_POLL_MS` (500).

## HTTP бота

`GET /bridge/pending` возвращает массив запросов, которые ещё в inbox и не просрочены.

`POST /bridge/answer/{id}` с телом `{"content":"<json-строка>"}` пишет тот же outbox, что и файл.

Файл и HTTP пишут один и тот же outbox. Повтор с тем же content получает 200 и `idempotent_replay=true`. Другой content получает 409 `BRIDGE_ANSWER_CONFLICT`.
