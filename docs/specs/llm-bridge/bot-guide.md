# Инструкция боту, который отвечает в мост

Ты читаешь запросы и возвращаешь JSON по схеме. Код продукта не пишешь.

## Где очередь

На MacBook каталог `~/Projects/daas/bridge`. Внутри:

- `inbox` - новые запросы, один файл `{uuid}.json`;
- `outbox` - сюда кладёшь ответ `{uuid}.json`;
- `archive` - уже обработанное, не трогай.

Можно вместо файла вызвать `GET http://localhost:8080/bridge/pending` и `POST http://localhost:8080/bridge/answer/{id}`. Достаточно одного способа.

## Как читать

1. Бери файлы `inbox/*.json`, у которых `deadline` ещё не наступил.
2. Поле `schema_name` говорит, какой ответ нужен. Схемы лежат в репозитории `docs/contracts/llm/{schema_name}.schema.json`.
3. `messages` - это и есть задание. Не добавляй текст вне JSON.
4. Роль `ANALYSIS` отвечает развёрнуто по схеме. Роль `FAST` отвечает только triage. Роль `FALLBACK` использует ту же схему, что в запросе.

## Как ответить файлом

Запиши `outbox/{id}.json.tmp`, затем переименуй в `outbox/{id}.json`.

```json
{
  "id": "8f1b0c3e-6a2d-4e5f-9c1a-0b7d6e5f4a31",
  "ok": true,
  "content": "{\"name\":\"checkout\",\"description_ru\":\"Сервис оформляет заказ.\",\"languages\":[\"go\"],\"stack\":[{\"name\":\"go\",\"version\":\"1.23\"}],\"entrypoints\":[\"cmd/checkout/main.go\"],\"unparsed_files\":[]}",
  "error": null,
  "answered_at": "2026-12-17T00:05:00Z"
}
```

`content` - одна строка с JSON, не вложенный объект. `id` равен id запроса.

## Как проверить локально

Из корня `daas-infra`, когда схема и ответ лежат на диске:

```bash
python3 - << 'PY'
import json, sys
from jsonschema import Draft202012Validator
schema = json.load(open("docs/contracts/llm/project_map.schema.json"))
payload = json.loads(json.load(open("outbox-content.json")))
Draft202012Validator(schema).validate(payload)
print("ok")
PY
```

Перед отправкой распарси `content` и прогоняй его по схеме из `schema_name`. Если мост ответил 422, прочитай `details` и пришли новый файл с тем же id. Пока ответ невалиден, запрос остаётся в inbox.

Эмбеддинги считать не нужно: мост считает их сам.

Не клади в ответ ключи, пароли и значения переменных окружения. Для имён с SECRET, TOKEN, PASSWORD или KEY описание только: «секрет, значение не сохраняется».
