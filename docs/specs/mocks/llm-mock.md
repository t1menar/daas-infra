# llm-mock

Каталог `daas-infra/mocks/llm-mock`. HTTP-процесс - FastAPI и uvicorn. Решение: [../../adr/0024-llm-provider-mock.md](../../adr/0024-llm-provider-mock.md).

```text
mocks/llm-mock/
  app.py
  fixtures/project_map.json
  fixtures/checkout/integrations.json
  fixtures/inventory/integrations.json
  fixtures/billing/integrations.json
  fixtures/<boutique-service>/integrations.json
  tests/test_mock.py
  Dockerfile
```

Общие файлы `{schema}.json` остаются запасным ответом. Для e2e обязательны каталоги ключей `checkout`, `inventory`, `billing` и десять имён из [../demo-services/online-boutique.md](../demo-services/online-boutique.md).

Выбор ответа:

1. Заголовок `X-Daas-Fixture-Key` равен имени сервиса.
2. Файл `fixtures/{key}/{schema}.json`, если он есть.
3. Иначе `fixtures/{schema}.json`.
4. Скрипт `POST /__mock/script` и элементы sequence с `model_role` перекрывают файл для указанной роли.

`fixtures/checkout/integrations.json` содержит HTTP на inventory и gRPC на billing. `fixtures/inventory/integrations.json` содержит топик `stock.reserved` с `broker_protocol=rabbitmq` и Postgres. `fixtures/billing/integrations.json` содержит HTTP на `fraud-detector.internal:8080` без известного сервиса. Фикстуры Boutique повторяют исходящие вызовы таблицы Online Boutique. Иначе AC-E2E-001 и AC-E2E-006 на mock невыполнимы.

Эмбеддинг считается функцией из [../../data/qdrant.md](../../data/qdrant.md). Тест сверяет вектор фразы `checkout` с эталоном той же функции, длина 1024.

Ключ авторизации мок не проверяет.

AC: AC-INFRA-005, AC-INFRA-006, AC-INFRA-016, AC-ANALYZER-016.
