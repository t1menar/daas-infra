# Демо B, inventory

Каталог `demo-services/b-inventory`. Язык Go.

```text
b-inventory/
  daas-meta.json
  README.md
  go.mod
  cmd/inventory/main.go
  api/openapi.yaml
  internal/bus/publish.go
  internal/store/db.go
```

- HTTP `POST /v1/reservations` на `:8080`, operationId `createReservation`.
- После резерва публикация в топик `stock.reserved` брокера RabbitMQ (`kind=broker`, `broker_protocol=rabbitmq`).
- База Postgres `inventory`.

Ожидаемые исходящие inventory:

| Куда | kind | sync | Уверенность |
| --- | --- | --- | --- |
| stock.reserved, role producer, protocol rabbitmq | broker | async | high |
| база inventory | db | sync | high |

Входящий HTTP от checkout появится, когда резолвер сопоставит хост `inventory:8080` с отпечатком этого сервиса.

Отпечаток себя: `http_host=inventory:8080`, `db=inventory`. Топик `stock.reserved` не является отпечатком inventory: интеграция broker имеет `role=producer`, а отпечаток потребителя держит billing.
