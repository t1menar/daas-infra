# Демо A, checkout

Каталог `demo-services/a-checkout`. Язык Go.

```text
a-checkout/
  daas-meta.json
  README.md
  go.mod
  cmd/checkout/main.go
  api/openapi.yaml
  internal/client/inventory.go
  internal/client/billing.go
  internal/store/db.go
```

Поведение кода, которое обязан увидеть разбор:

- HTTP сервер слушает `:8080`, маршрут `POST /v1/orders`.
- `internal/client/inventory.go` вызывает `POST http://inventory:8080/v1/reservations`.
- `internal/client/billing.go` вызывает gRPC `billing.Billing/Charge` на хост `billing:9090`.
- `internal/store/db.go` открывает Postgres DSN с именем базы `checkout`.
- `api/openapi.yaml` содержит operationId `createOrder` на `POST /v1/orders`.

Ожидаемые интеграции checkout:

| Куда | kind | sync | Уверенность |
| --- | --- | --- | --- |
| inventory | http | sync | high, контракт и хост |
| billing | grpc | sync | high, proto method |
| база checkout | db | sync | high |

Отпечатки, которые сервис публикует о себе: `http_host=checkout:8080`, `db=checkout`.

README на русском, 10-20 строк, чтобы шаг документации имел опору.
