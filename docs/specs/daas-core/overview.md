# daas-core

Go 1.23. Единственный публичный HTTP API продукта и единственный публикатор outbox.

Слои, ошибки, логи и покрытие: [../../engineering-standards.md](../../engineering-standards.md). Дерево: [packages.md](packages.md). Контракт: [../../contracts/openapi/daas-core.yaml](../../contracts/openapi/daas-core.yaml).

## Что делает

- создаёт тенант и сервис;
- отдаёт паспорт, документацию, граф, поиск;
- принимает CI-обновление и батчит его;
- публикует outbox, отдаёт SSE, ведёт DLQ и админские команды;
- резолвит заглушки.

Не считает эмбеддинги и не пишет Qdrant, кроме чтения в поиске.

## Старт

1. Проверить env из [config.md](config.md).
2. Применить миграции ролью migrator.
3. Поднять HTTP, диспетчер outbox, reaper и приёмник `q.dlq`.

`GET /healthz` не трогает зависимости. `GET /readyz` проверяет `SELECT 1`, соединение AMQP и `GET {qdrant}/collections`.

## Покрытие

80% statements пакетов `internal`, кроме `internal/platform`. Тесты use case с фейковым репозиторием и один интеграционный тест миграции на чистом Postgres 16.
