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

Общие файлы `{schema}.json` остаются запасным ответом и ссылаются только на `README.md`, который есть в каждом демо-клоне. Для e2e обязательны каталоги ключей `checkout`, `inventory`, `billing`, `fraud-detector`, `svc-schema-fail`, десять имён Boutique и `svc-01`..`svc-10`. `svc-schema-fail` хранит только `documentation.json` и ссылается на README каталога `demo-services/a-checkout`: это фикстура AC-E2E-010, не отдельный git-клон. Нормативный JSON лежит в `mocks/llm-mock/fixtures`. `scripts/check_fixture_refs.py` проверяет, что каждый `source_ref`, `code_path` и `entrypoint` существует в каталоге сервиса и что `end_line` не больше числа строк.

Выбор ответа:

1. Заголовок `X-Daas-Fixture-Key` равен имени сервиса.
2. Файл `fixtures/{key}/{schema}.json`, если он есть.
3. Иначе `fixtures/{schema}.json`.
4. Скрипт `POST /__mock/script` и элементы sequence с `model_role` перекрывают файл для указанной роли.

Содержимое `integrations.json`, от которого собирается граф:

| Ключ | Исходящие | Свои fingerprints |
| --- | --- | --- |
| checkout | http `inventory:8080` alias inventory, grpc `billing.Billing` alias billing, db `checkout` | `http_host=checkout:8080`, `db=checkout` |
| svc-schema-fail | нет своего integrations.json, берётся общий пустой | нет |
| inventory | broker `stock.reserved` role producer protocol rabbitmq, db `inventory` | `http_host=inventory:8080`, `db=inventory` |
| billing | broker `stock.reserved` role consumer protocol rabbitmq, http `fraud-detector.internal:8080`, db `billing_db` | `grpc_service=billing.Billing`, `db=billing_db` |
| fraud-detector | нет | `http_host=fraud-detector.internal:8080` |
| frontend | grpc на Cart, ProductCatalog, Currency, Recommendation, Ad, Checkout, Shipping | нет |
| checkoutservice | grpc на Cart, ProductCatalog, Currency, Shipping, Payment, Email | `grpc_service=hipstershop.CheckoutService` |
| recommendationservice | grpc `hipstershop.ProductCatalogService` | `grpc_service=hipstershop.RecommendationService` |
| cartservice | db `redis` | `grpc_service=hipstershop.CartService`, `db=redis` |
| productcatalogservice, currencyservice, paymentservice, shippingservice, emailservice, adservice | нет | свой `grpc_service=hipstershop.<Service>` |
| svc-01..svc-10 | нет | `http_host=<имя>:8080` |

Имена gRPC Boutique: `hipstershop.CartService`, `ProductCatalogService`, `CurrencyService`, `RecommendationService`, `AdService`, `CheckoutService`, `ShippingService`, `PaymentService`, `EmailService`. У исходящего вызова `confidence_hint=medium`, `target_alias` пустой: ребро появляется только потому, что у цели есть этот `grpc_service`. `fixtures/checkout/triage.json` имеет class `local` и раздел `overview`. `fixtures/checkout/minimal_edit.json` меняет текст этого раздела. `fixtures/checkout/documentation.json` содержит слово «заказ». Общий triage имеет class `cosmetic`.

Эмбеддинг считается функцией из [../../data/qdrant.md](../../data/qdrant.md). Тест сверяет вектор фразы `checkout` с эталоном той же функции, длина 1024.

Ключ авторизации мок не проверяет.

AC: AC-INFRA-005, AC-INFRA-006, AC-INFRA-016, AC-ANALYZER-016.
