# Демо C, billing

Каталог `demo-services/c-billing`. Язык Go для gRPC-сервера и HTTP-клиента.

```text
c-billing/
  daas-meta.json
  README.md
  go.mod
  cmd/billing/main.go
  api/billing.proto
  internal/bus/consume.go
  internal/client/fraud.go
```

- gRPC сервис `billing.Billing`, метод `Charge`, порт `:9090`.
- Потребитель топика `stock.reserved`, интеграция broker `role=consumer`. Своего отпечатка `grpc_service=billing.Billing` достаточно, чтобы checkout нашёл этот сервис.
- HTTP-клиент `POST http://fraud-detector.internal:8080/v1/check`. Сервиса с таким хостом в каталоге нет.

Ожидаемые интеграции billing. Базы нет.

| Куда | kind | sync | Уверенность |
| --- | --- | --- | --- |
| stock.reserved, role consumer, protocol rabbitmq | broker | async | high |
| fraud-detector.internal:8080 | http | sync | low |

Ожидание: ребро inventory -> billing по топику, ребро checkout -> billing по gRPC, ребро billing -> stub `http_host:fraud-detector.internal:8080` с подписью «не инициализирован». Уверенность stub-ребра `low`, пока нет контракта второй стороны: клиент есть, цели нет. UI показывает пунктир. Resolve billing снимает stub `topic:stock.reserved`, даже если inventory инициализирован раньше.

Тенант при заведении в e2e - `payments`, не `shop`.

Когда e2e позже регистрирует сервис `fraud-detector` с отпечатком `http_host=fraud-detector.internal:8080`, резолвер заменяет заглушку. Это AC-E2E-004. Сам репозиторий fraud-detector в комплекте демо не обязателен: достаточно минимального сервиса-заглушки в том же тесте, с одним README и `daas-meta.json`. Его кладёт задача T-E2E-001 в `demo-services/fraud-detector`.
