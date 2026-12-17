# llm-mock

Каталог `daas-infra/mocks/llm-mock`. HTTP-процесс - FastAPI и uvicorn. Решение: [../../adr/0024-llm-provider-mock.md](../../adr/0024-llm-provider-mock.md).

```text
mocks/llm-mock/
  app.py
  fixtures/project_map.json
  fixtures/modules.json
  fixtures/api.json
  fixtures/integrations.json
  fixtures/documentation.json
  fixtures/chunks.json
  fixtures/triage.json
  fixtures/minimal_edit.json
  fixtures/diagnostic.json
  fixtures/triage.sequence.json
  tests/test_mock.py
  Dockerfile
```

Фикстура `{name}.json` - тело `choices[0].message.content` как объект. Мок сериализует его в строку content ответа OpenAI.

`triage.sequence.json` - массив таких объектов для проверки повторов. Тест шлёт заголовок `X-Daas-Mock-Error: 429` на первый вызов отдельно, фикстура sequence нужна для «первый элемент schema_fail, второй валидный», если заголовок не используется. Заголовок `X-Daas-Mock-Error` сильнее файла и действует на один запрос.

Эмбеддинг считается функцией из [../../data/qdrant.md](../../data/qdrant.md). Тест сверяет вектор фразы `checkout` с эталоном, посчитанным той же функцией в тесте, длина 1024, норма около 1.

Ключ не проверяется.

AC: AC-INFRA-005, AC-INFRA-006, AC-ANALYZER-016.
