# llm-bridge

Код: `daas-infra/mocks/llm-bridge`. Решение: [../../adr/0025-llm-bridge.md](../../adr/0025-llm-bridge.md). Эмбеддинги: [../../adr/0026-bridge-embeddings.md](../../adr/0026-bridge-embeddings.md).

## Дерево

```text
mocks/llm-bridge/
  app.py
  queue.py
  schema_check.py
  embeddings.py
  tests/test_bridge.py
  Dockerfile
  README.md
```

Слои: HTTP handler в `app.py` вызывает use case очереди. Очередь не знает про FastAPI или stdlib-сервер. Проверка схемы вызывает `jsonschema` Draft 2020-12.

Покрытие тестами: все ветки приёма ответа (файл, HTTP, конфликт, просрочка, плохая схема) без порога 80%, потому что это мок infra. Тесты обязаны закрывать AC-INFRA-007 .. AC-INFRA-010.

## Поведение chat

`POST /v1/chat/completions` создаёт id, пишет inbox, ждёт ответ до `deadline`. Deadline = now + `DAAS_LLM_BRIDGE_TIMEOUT_SEC`. Когда появляется валидный `outbox/{id}.json` или тот же ответ пришёл HTTP, соединение завершается телом chat completion. Content ответа - строка JSON.

Пока ожидание идёт, воркер analyzer уже подтвердил RabbitMQ и обновляет heartbeat. Мост про это не знает.

## Эмбеддинги

`POST /v1/embeddings` не создаёт файл inbox. Вектор считается в процессе. Режим `deterministic` или `remote`, см. ADR-0026. Ответ OpenAI: `data[0].embedding` длины 1024.
