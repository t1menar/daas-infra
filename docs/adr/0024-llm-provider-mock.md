# ADR-0024. Режим LLM mock и фикстуры

- Статус: принято
- Дата: 2026-12-17
- Временное: нет
- Требует подтверждения архитектора: нет

## Контекст

Инициализация должна прогоняться на ноутбуке без ключа и без сети. Тесты ретраев и fallback должны быть детерминированными.

## Решение

`DAAS_LLM_PROVIDER` принимает `real`, `mock`, `bridge`. Дефолт `mock`.

Эмулятор - процесс `mocks/llm-mock` в `daas-infra`, образ в профиле compose `test`. HTTP-процесс моков `llm-mock`, `llm-bridge` и `ci-emulator` один и тот же: FastAPI и uvicorn. Другой фреймворк не подставляется. Контракт llm-mock: `POST /v1/chat/completions` и `POST /v1/embeddings`, разбор заголовков как у OpenAI.

Analyzer на каждый chat шлёт заголовки `X-Daas-Model-Role` (`ANALYSIS`, `FAST`, `EMBEDDING`, `FALLBACK`) и `X-Daas-Fixture-Key` (имя сервиса, нижний регистр, например `checkout`).

Выбор фикстуры chat, по порядку:

1. Если для пары (role, schema, key) есть непроигранный элемент скрипта `POST /__mock/script`, берётся он.
2. Файл `{fixtures}/{key}/{schema}.json`, если заголовок ключа не пуст и файл есть.
3. Файл `{fixtures}/{schema}.json`.
4. Файл `{fixtures}/{key}/{schema}.sequence.json` или `{fixtures}/{schema}.sequence.json`: массив объектов. Элемент либо тело JSON ответа, либо `{"error":"429","model_role":"ANALYSIS"}`. Элемент с `model_role` применяется только к этой роли. После конца массива повторяется последний элемент.
5. Нет файла - 404, `code=MOCK_FIXTURE_NOT_FOUND`.

`POST /__mock/script` заменяет очередь. Тело:

```json
{"items":[{"model_role":"ANALYSIS","schema":"project_map","error":"429"},{"model_role":"FALLBACK","schema":"project_map","fixture":"project_map"}]}
```

`error` одно из `401`, `403`, `429`, `500`, `timeout`, `invalid_json`, `schema_fail`. Следующий подходящий запрос снимает один элемент. `DELETE /__mock/script` очищает очередь.

Заголовок `X-Daas-Mock-Error` по-прежнему сильнее файла и скрипта и действует на один запрос. Допустимые значения те же, плюс `401` и `403`.

Фикстуры `fixtures/checkout`, `fixtures/inventory`, `fixtures/billing` и `fixtures/<имя сервиса Boutique>` обязательны для e2e на mock: их `integrations.json` различаются и содержат рёбра из спек демо и Online Boutique. Общий `fixtures/integrations.json` - запасной ответ, не граф стенда.

Эмбеддинги всегда считаются детерминированным алгоритмом из [../data/qdrant.md](../data/qdrant.md), размерность 1024. Фикстур векторов нет. Тот же заголовок ошибки работает и для embeddings.

Ключ авторизации мок не проверяет.

## Альтернативы

- Записи VCR реального API. Они протухают при смене промпта и могут случайно сохранить ключ.
- Мок внутри процесса analyzer. Тогда CI-профиль compose не проверяет сеть и контракт HTTP.

## Обоснование

Имя JSON Schema уже уникально для каждого шага. Сопоставление по нему не зависит от формулировки промпта. Отдельный процесс ловит ошибки клиента так же, как real.

## Последствия

Промпт обязан передавать `response_format.json_schema.name` из списка схем в `docs/contracts/llm/`. Смена имени схемы без фикстуры ломает mock-прогон сразу, а не тихим 404 в середине ночи.
