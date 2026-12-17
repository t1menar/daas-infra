# Compose

Файл `compose.yaml` в корне `daas-infra`.

## Образы

| Сервис | Образ |
| --- | --- |
| postgres | `postgres:16` |
| qdrant | `qdrant/qdrant:v1.12.5` |
| rabbitmq | `rabbitmq:4-management` |
| nginx | `nginx:1.27-alpine` |

Postgres init-скрипт `deploy/postgres-init.sh` создаёт роли `daas_migrator`, `daas_core`, `daas_analyzer` с паролями из env `DAAS_ROLE_PASSWORD` (один пароль на три роли на локальном стенде, плейсхолдер `change-me`). Скрипт не хранит пароль в репозитории: читает окружение контейнера.

Healthcheck:

- postgres: `pg_isready -U daas`
- qdrant: `GET /readyz` или TCP 6333
- rabbitmq: `rabbitmq-diagnostics -q ping`
- nginx: `GET /healthz`

Зависимости приложений используют `condition: service_healthy`.

## Nginx

`deploy/nginx.conf`:

- `/` -> `frontend:80`
- `/api/` -> `core:8080`
- `/mcp/` -> `mcp:8080`
- `/bridge/` включается файлом `deploy/nginx-bridge.conf`, который монтируется только в профиле `test`
- `/healthz` отдаёт `ok` самим Nginx

Для `/api/v1/events`: `proxy_buffering off`, `proxy_read_timeout 3600s`.

## RabbitMQ definitions

`deploy/rabbitmq-definitions.json` объявляет обмены `daas.jobs`, `daas.retry`, `daas.dlx` и очереди из [../../contracts/asyncapi/daas-rabbitmq.yaml](../../contracts/asyncapi/daas-rabbitmq.yaml). Политика `consumer_timeout` = `DAAS_RABBIT_CONSUMER_TIMEOUT_MS` на очередях jobs.

## Мост

Профиль `test` монтирует каталог хоста `${DAAS_BRIDGE_HOST_DIR:-./.bridge}` в `/bridge` контейнера llm-bridge. В README сказано, что на MacBook это `~/Projects/daas/bridge`. Каталог `.bridge` в `.gitignore`.

AC: AC-INFRA-001, AC-INFRA-002, AC-INFRA-003, AC-INFRA-004.
