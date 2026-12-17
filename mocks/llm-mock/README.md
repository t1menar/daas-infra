# llm-mock

HTTP-мок провайдера LLM для профиля `test`. Контракт: [docs/specs/mocks/llm-mock.md](../../docs/specs/mocks/llm-mock.md), [ADR-0024](../../docs/adr/0024-llm-provider-mock.md).

## Запуск

Переменные только из окружения. Секретов в коде нет, ключ авторизации не читается и не пишется в лог.

```bash
DAAS_LLM_MOCK_FIXTURES="$PWD/fixtures" \
DAAS_LLM_MOCK_ADDR=:8090 \
DAAS_EMBEDDING_DIM=1024 \
DAAS_LOG_LEVEL=info \
python3 app.py
```

В compose адрес `http://llm-mock:8090`. Проверка жизни: `GET /healthz` возвращает `{"status":"ok"}`.

## Слои

```text
handler (app.py)
  -> catalog.py, mockscript.py, embedding.py
    -> каталог fixtures
```

`embedding.py` не импортирует FastAPI. Вектор считается так же, как в [docs/data/qdrant.md](../../docs/data/qdrant.md): SHA-256, блоки по 4 байта, отображение в [-1, 1), затем L2-норма. Длина 1024.

## Что уже отвечает

- `POST /v1/chat/completions` отдает JSON фикстуры в `choices[0].message.content`.
- Имя схемы берется из `response_format.json_schema.name`.
- `X-Daas-Fixture-Key` выбирает `fixtures/{key}/{schema}.json`, иначе общий `fixtures/{schema}.json`.
- `X-Daas-Model-Role` участвует в скрипте и в `*.sequence.json`.
- `X-Daas-Mock-Error`: `401`, `403`, `429`, `500`, `timeout` (HTTP 504), `invalid_json`, `schema_fail`. Заголовок сильнее скрипта и действует на один запрос, в том числе на `POST /v1/embeddings`.
- `POST /__mock/script` заменяет очередь. `GET /__mock/script` показывает ее. `DELETE /__mock/script` очищает.
- Нет файла фикстуры: HTTP 404, код `MOCK_FIXTURE_NOT_FOUND`.

Логи - JSON в stdout. Поля `ts`, `level`, `service`, `msg`. Тело промпта и заголовок Authorization в лог не попадают.
