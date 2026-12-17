# ADR-0044. Как называются типы интеграций

- Статус: принято
- Дата: 2026-12-17
- Временное: нет
- Требует подтверждения архитектора: нет

## Контекст

Утверждённый дизайн называет типы связи HTTP, gRPC, брокер и БД. Отдельных kind для Kafka, RabbitMQ, GraphQL и WebSocket в дизайне нет. В enum их нельзя добавить, не меняя дизайн.

## Решение

`integration.kind` остаётся `http`, `grpc`, `broker`, `db`.

- Kafka и RabbitMQ - это `kind=broker` и `broker_protocol` `kafka` или `rabbitmq`. Иной брокер - `other`.
- Обычный HTTP - `kind=http`, `api_style` пустой.
- GraphQL и WebSocket - `kind=http` и `api_style` `graphql` или `websocket`. Транспорт у них HTTP.
- Демо B публикует `stock.reserved` как `broker` / `rabbitmq`.

Поле обязательно согласовано CHECK в DDL.

## Альтернативы

- Расширить enum kind. Это уже другой дизайн, чем четыре типа из постановки.
- Не различать Kafka и RabbitMQ. Демо и паспорт тогда не отвечают, какой брокер.

## Обоснование

Четыре kind совпадают с дизайном и с бейджем графа. Протокол брокера и стиль HTTP - уточнение, а не пятый тип ребра.

## Последствия

OpenAPI отдаёт `broker_protocol` и `api_style`. AC-ANALYZER-046 проверяет топик демо B.
