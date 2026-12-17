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

Healthcheck, команды ровно такие, интервал 5 с, timeout 3 с, retries 20:

- postgres: `pg_isready -U daas -d daas`
- qdrant: bash в образе `qdrant/qdrant:v1.12.5` делает HTTP GET `http://127.0.0.1:6333/readyz` и считает успехом строку `200 OK`. TCP без HTTP не используется.
- rabbitmq: `rabbitmq-diagnostics -q ping`
- nginx: `wget -q -O - http://127.0.0.1/healthz` в образе `nginx:1.27-alpine`

Команда qdrant:

```yaml
test: ["CMD-SHELL", "bash -c 'exec 3<>/dev/tcp/127.0.0.1/6333 && printf \"GET /readyz HTTP/1.1\\r\\nHost: 127.0.0.1\\r\\nConnection: close\\r\\n\\r\\n\" >&3 && grep -q \"200 OK\" <&3'"]
```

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
