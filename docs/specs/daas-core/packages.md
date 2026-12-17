# Пакеты daas-core

```text
daas-core/
  cmd/core/main.go
  internal/platform/config/config.go
  internal/platform/log/log.go
  internal/platform/httpx/router.go
  internal/platform/httpx/error.go
  internal/platform/postgres/db.go
  internal/platform/rabbit/client.go
  internal/platform/qdrant/search.go
  internal/platform/crypto/token.go
  internal/platform/outbox/dispatcher.go
  internal/identity/model.go
  internal/identity/service.go
  internal/identity/repo.go
  internal/identity/handler.go
  internal/catalog/model.go
  internal/catalog/service.go
  internal/catalog/repo.go
  internal/catalog/handler.go
  internal/docs/model.go
  internal/docs/service.go
  internal/docs/repo.go
  internal/docs/handler.go
  internal/graph/model.go
  internal/graph/service.go
  internal/graph/repo.go
  internal/graph/handler.go
  internal/resolver/service.go
  internal/resolver/repo.go
  internal/resolver/worker.go
  internal/search/service.go
  internal/search/handler.go
  internal/ci/service.go
  internal/ci/handler.go
  internal/ci/batcher.go
  internal/ops/service.go
  internal/ops/handler.go
  internal/ops/dlq_worker.go
  internal/ops/reaper.go
  internal/sse/handler.go
  migrations/000001_init.up.sql
  migrations/000001_init.down.sql
  contracts/routes.txt
  .golangci.yml
  Dockerfile
  README.md
```

`migrations/000001_init.down.sql` удаляет таблицы в порядке, обратном FK, и типы enum. Он нужен инструменту миграций и не вызывается на стенде с данными.

Handler не импортирует `pgx`. Repo не импортирует `net/http`. Модель домена не имеет json-тегов: теги стоят на DTO в файле handler.

Линтер: набор из [../../engineering-standards.md](../../engineering-standards.md), раздел 8. Файл `.golangci.yml` включает ровно `errcheck`, `govet`, `staticcheck`, `revive`, `ineffassign`, `unused`, `gofmt`, `goimports`, таймаут 5m.
