# Compose

Файл `compose.yaml` в корне `daas-infra`.

## Образы

| Сервис | Образ |
| --- | --- |
| postgres | `postgres:16` |
| qdrant | `qdrant/qdrant:v1.12.5` |
| rabbitmq | `rabbitmq:4.4.2-management@sha256:55a4d0c7057da93a9888eaba861745a673c863b6fd161e2bb01f0de4802c1df5` |
| nginx | `nginx:1.27-alpine` |

Postgres init-скрипт `deploy/postgres-init.sh` создаёт роли `daas_migrator`, `daas_core`, `daas_analyzer` с паролями из env `DAAS_ROLE_PASSWORD` (один пароль на три роли на локальном стенде, плейсхолдер `change-me`). Скрипт не хранит пароль в репозитории: читает окружение контейнера. Скрипт делает `daas_migrator` владельцем схемы `public` и выдаёт этой роли `USAGE` и `CREATE` на схеме и `CREATE` на базе из `POSTGRES_DB`. В PostgreSQL 16 у `PUBLIC` нет `CREATE` на схеме `public`, без этих прав старт core не создаёт `schema_migrations`. Повторный запуск скрипта безопасен: роль создаётся только если её ещё нет, смена владельца и `GRANT` повторяются без ошибки.

Healthcheck, команды ровно такие, интервал 5 с, timeout 3 с, retries 20:

- postgres: `pg_isready -U daas -d daas`
- qdrant: bash в образе `qdrant/qdrant:v1.12.5` делает HTTP GET `http://127.0.0.1:6333/readyz` и считает успехом строку `200 OK`. TCP без HTTP не используется.
- rabbitmq: `rabbitmq-diagnostics -q check_running`
- nginx: `wget -q -O - http://127.0.0.1/healthz` в образе `nginx:1.27-alpine`

Образ RabbitMQ закреплён на `4.4.2-management`. Digest выше - это multi-arch OCI index (`linux/amd64` и `linux/arm64`), не манифест одной платформы. Плавающий тег `rabbitmq:4-management` приводил к `4.4.0`, который зависает на импорте definitions на строке `Importing concurrently 1 users...` (rabbitmq-server 17914). `check_running` остаётся красным, пока брокер не дочитал definitions. `ping` это зависание не видит. Лимит памяти rabbitmq остаётся `384m`.

Команда qdrant:

```yaml
test: ["CMD-SHELL", "bash -c 'exec 3<>/dev/tcp/127.0.0.1/6333 && printf \"GET /readyz HTTP/1.1\\r\\nHost: 127.0.0.1\\r\\nConnection: close\\r\\n\\r\\n\" >&3 && grep -q \"200 OK\" <&3'"]
```

Зависимости приложений используют `condition: service_healthy`.

## Память

Финальный запуск: MacBook M1 Pro, 16 ГБ, arm64. У каждого сервиса в `compose.yaml` ровно один предел `deploy.resources.limits.memory`. Других лимитов нет.

| Сервис | Память | Профиль |
| --- | --- | --- |
| postgres | 512m | всегда |
| qdrant | 1024m | всегда |
| rabbitmq | 384m | всегда |
| nginx | 64m | всегда |
| core | 256m | всегда |
| analyzer | 1024m | всегда |
| frontend | 64m | всегда |
| mcp | 256m | всегда |
| llm-mock | 128m | test |
| llm-bridge | 128m | test |
| ci-emulator | 64m | test |
| demo-a | 64m | test |
| demo-b | 64m | test |
| demo-c | 64m | test |

Сумма всегда включённых сервисов 3584m. Профиль `test` добавляет 512m. Вместе 4096m. Решение: [ADR-0039](../../adr/0039-compose-memory.md).

`DAAS_LLM_MAX_CONCURRENCY` остаётся 2: на этом ноутбуке analyzer не держит больше двух ответов модели сразу.

## Nginx

`deploy/nginx.conf`:

- На хосте опубликован порт `8080:80`. k6 и браузер ходят на `http://127.0.0.1:8080`
- `/` -> `frontend:8080`. Контейнер frontend слушает 8080, не 80
- `location /internal/ { return 404; }` стоит раньше `location /`, поэтому внутренний git-credential не попадает в frontend
- `location = /api/healthz` проксирует на `http://core:8080/healthz` без префикса `/api`
- `location /api/` проксирует на `http://core:8080` и сохраняет URI, потому что маршруты core уже начинаются с `/api/v1`
- `location = /mcp/healthz` проксирует на `http://mcp:8080/healthz`
- `location /mcp/` проксирует на `http://mcp:8080` и сохраняет URI
- `/bridge/` включается файлом `deploy/nginx-bridge.conf`, который монтируется только в профиле `test`. `location = /bridge/healthz` проксирует на `http://llm-bridge:8091/healthz`
- `/healthz` отдаёт `ok` самим Nginx

Для `/api/v1/events`: `proxy_buffering off`, `proxy_read_timeout 3600s`.

## RabbitMQ definitions

`deploy/rabbitmq-definitions.json` объявляет обмены `daas.jobs`, `daas.retry`, `daas.dlx` и очереди из [../../contracts/asyncapi/daas-rabbitmq.yaml](../../contracts/asyncapi/daas-rabbitmq.yaml). Политика `consumer_timeout` = `DAAS_RABBIT_CONSUMER_TIMEOUT_MS` на очередях jobs.

## Мост

Профиль `test` монтирует каталог хоста `${DAAS_BRIDGE_HOST_DIR:-./.bridge}` в `/bridge` контейнера llm-bridge. В README сказано, что на MacBook это `~/Projects/daas/bridge`. Каталог `.bridge` в `.gitignore`.

Перед профилем test хост запускает `scripts/init-demo-repos.sh`. Профиль задаёт `DAAS_PROFILE=test` и `DAAS_CLOCK_NOW=2026-12-02T00:00:00Z`. Порог `DAAS_STALE_AFTER_DAYS` остаётся 90. Коммит `2026-12-01` свежий относительно этих часов и не зависит от системного времени. Профиль монтирует рабочую копию `./.demo-work` в `/demo` контейнера analyzer, режим rw. Источник `demo-services/` не монтируется. Analyzer клонирует `file:///demo/a-checkout`, `file:///demo/b-inventory`, `file:///demo/c-billing` и остальные пути из [ADR-0048](../../adr/0048-demo-file-urls.md). В источник тест не коммитит.

Сервисы `demo-a`, `demo-b`, `demo-c` собирают задачи T-INFRA-007, T-INFRA-008 и T-INFRA-009 из `demo-services/a-checkout`, `b-inventory` и `c-billing`. В каждом каталоге лежит `Dockerfile`: база `alpine:3.20`, `USER daas` uid 10001, `httpd` отдаёт файл `/srv/healthz` телом `ok`. Порты внутри сети `daas`: `demo-a:8080`, `demo-b:8080`, `demo-c:9090`. Наружу порты не публикуются. Это процессы для AC-INFRA-002, не замена git-клона.

AC: AC-INFRA-001, AC-INFRA-002, AC-INFRA-003, AC-INFRA-004, AC-INFRA-013, AC-INFRA-014.
