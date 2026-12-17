# Переменные окружения

Значения-примеры без секретов: [../../.env.example](../../.env.example). Локальный `.env` в git не попадает ([../../.gitignore](../../.gitignore)).

Типы: `string`, `int`, `bool`, `url`, `duration` задаётся целым числом секунд или миллисекунд, как сказано в имени. Пустое значение строки значит «не задано».

Нормализация `DAAS_LLM_API_KEY` и `DAAS_GIT_DEPLOY_TOKEN`: обрезать пробелы по краям; если значение в двойных или одинарных кавычках целиком, снять одну пару кавычек; если после этого есть префикс `Bearer ` (с пробелом), снять его. В логи значение не пишется.

| Имя | Тип | Дефолт | Кто читает | Смысл |
| --- | --- | --- | --- | --- |
| `POSTGRES_USER` | string | `daas` | Postgres | суперпользователь контейнера, только для init |
| `POSTGRES_PASSWORD` | string | нет | Postgres | пароль суперпользователя, обязателен в compose |
| `POSTGRES_DB` | string | `daas` | Postgres | имя базы |
| `DAAS_ROLE_PASSWORD` | string | нет | Postgres init | пароль ролей daas_core, daas_analyzer, daas_migrator |
| `DAAS_BRIDGE_HOST_DIR` | string | `./.bridge` | compose | каталог хоста, который монтируется в мост |
| `DAAS_DATABASE_URL` | url | нет | core | DSN роли `daas_core` |
| `DAAS_ANALYZER_DATABASE_URL` | url | нет | analyzer | DSN роли `daas_analyzer` |
| `DAAS_MIGRATOR_DATABASE_URL` | url | нет | core | DSN роли `daas_migrator`, только миграции |
| `RABBITMQ_DEFAULT_USER` | string | `daas` | RabbitMQ | пользователь брокера |
| `RABBITMQ_DEFAULT_PASS` | string | нет | RabbitMQ | пароль брокера |
| `DAAS_RABBITMQ_URL` | url | нет | core, analyzer | AMQP URL |
| `DAAS_QDRANT_URL` | url | `http://qdrant:6333` | core, analyzer | HTTP Qdrant |
| `DAAS_QDRANT_API_KEY` | string | пусто | core, analyzer | ключ Qdrant, локально пустой |
| `DAAS_QDRANT_ALIAS` | string | `docs_active` | core, analyzer | алиас активной коллекции |
| `DAAS_TOKEN_ENCRYPTION_KEY` | string | нет | core | base64 32 байт, AES-256-GCM, версия ключа 1 |
| `DAAS_TOKEN_ENCRYPTION_KEY_PREVIOUS` | string | пусто | core | прошлый ключ для расшифровки при ротации |
| `DAAS_LLM_PROVIDER` | string | `mock` | analyzer, bridge | `real`, `mock` или `bridge` |
| `DAAS_LLM_BASE_URL` | url | `https://api.timeweb.ai/v1` | analyzer | базовый URL real-провайдера, без завершающего слэша в использовании |
| `DAAS_LLM_API_KEY` | string | пусто | analyzer | ключ real-провайдера, обязателен только при `real` и при bridge-эмбеддингах `remote` |
| `DAAS_LLM_MODEL_ANALYSIS` | string | `anthropic/claude-sonnet-5` | analyzer | роль ANALYSIS |
| `DAAS_LLM_MODEL_FAST` | string | `openai/gpt-5.4-nano` | analyzer | роль FAST, только triage |
| `DAAS_LLM_MODEL_EMBEDDING` | string | `timeweb/bge-m3` | analyzer | роль EMBEDDING |
| `DAAS_LLM_MODEL_FALLBACK` | string | `deepseek/deepseek-v4-pro` | analyzer | роль FALLBACK |
| `DAAS_LLM_TIMEOUT_ANALYSIS_SEC` | int | `180` | analyzer | таймаут одного HTTP-вызова ANALYSIS в режиме real |
| `DAAS_LLM_TIMEOUT_FAST_SEC` | int | `45` | analyzer | таймаут FAST |
| `DAAS_LLM_TIMEOUT_EMBEDDING_SEC` | int | `30` | analyzer | таймаут embeddings |
| `DAAS_LLM_TIMEOUT_FALLBACK_SEC` | int | `180` | analyzer | таймаут FALLBACK |
| `DAAS_LLM_BRIDGE_TIMEOUT_SEC` | int | `900` | analyzer, bridge | дедлайн запроса в режиме bridge |
| `DAAS_LLM_MAX_RETRIES` | int | `3` | analyzer | повторы первичной модели до fallback |
| `DAAS_LLM_RETRY_BASE_SEC` | int | `1` | analyzer | база экспоненциального ожидания |
| `DAAS_LLM_RETRY_CAP_SEC` | int | `30` | analyzer | потолок ожидания между повторами |
| `DAAS_LLM_MAX_CONCURRENCY` | int | `2` | analyzer | одновременные LLM-вызовы |
| `DAAS_LLM_RPM` | int | `20` | analyzer | запросов в минуту к real; `0` в mock и bridge значит без лимита |
| `DAAS_INIT_TOKEN_BUDGET` | int | `1000000` | analyzer | потолок токенов одной инициализации |
| `DAAS_STEP_TOKEN_CEILING_PROJECT_MAP` | int | `80000` | analyzer | потолок шага project_map |
| `DAAS_STEP_TOKEN_CEILING_MODULES` | int | `120000` | analyzer | потолок шага modules |
| `DAAS_STEP_TOKEN_CEILING_API` | int | `150000` | analyzer | потолок шага api |
| `DAAS_STEP_TOKEN_CEILING_INTEGRATIONS` | int | `150000` | analyzer | потолок шага integrations |
| `DAAS_STEP_TOKEN_CEILING_DOCUMENTATION` | int | `350000` | analyzer | потолок шага documentation |
| `DAAS_STEP_TOKEN_CEILING_CHUNKS` | int | `100000` | analyzer | потолок шага chunks |
| `DAAS_DIAGNOSE_TOKEN_BUDGET` | int | `200000` | analyzer | потолок job diagnose |
| `DAAS_DIAGNOSE_MAX_ROUNDS` | int | `8` | analyzer | раунды инструментов диагноста |
| `DAAS_UPDATE_BATCH_WINDOW_SEC` | int | `30` | core | тишина после последнего коммита, после которой батч закрывается |
| `DAAS_UPDATE_BATCH_MAX_COMMITS` | int | `20` | core | закрыть батч сразу, когда коммитов столько |
| `DAAS_UPDATE_BATCH_MAX_WAIT_SEC` | int | `120` | core | закрыть батч, даже если коммиты продолжают приходить, считая от первого |
| `DAAS_UPDATE_DIFF_MAX_BYTES` | int | `524288` | core | порог несжатого diff, байты; выше - полный реанализ |
| `DAAS_UPDATE_DIFF_MAX_FILES` | int | `80` | core | порог числа файлов |
| `DAAS_UPDATE_DIFF_MAX_UNCOMPRESSED_BYTES` | int | `5242880` | core | жёсткий предел распаковки |
| `DAAS_UPDATE_DIFF_MAX_COMPRESSED_BYTES` | int | `1048576` | core | жёсткий предел тела gzip |
| `DAAS_STALE_AFTER_DAYS` | int | `90` | core, analyzer | порог устаревания по дате коммита. Reaper core и подготовка git analyzer читают одно значение. Профиль test порог не меняет |
| `DAAS_PROFILE` | string | пусто | core, analyzer | значение `test` разрешает подмену часов. В других профилях переменная часов игнорируется |
| `DAAS_CLOCK_NOW` | string | пусто | core, analyzer | момент RFC3339 для сравнения `last_commit_at` с порогом. Читается только при `DAAS_PROFILE=test`. Профиль test задаёт `2026-12-02T00:00:00Z`, поэтому коммит `2026-12-01` свежий |
| `DAAS_GIT_DEPLOY_TOKEN` | string | пусто | analyzer | общий токен, если у тенанта своего нет |
| `DAAS_GIT_HTTP_TIMEOUT_SEC` | int | `60` | analyzer | таймаут ls-remote и HTTP API провайдера |
| `DAAS_GITHUB_API_URL` | url | `https://api.github.com` | analyzer | база GitHub API. Тест подставляет локальный фикстурный сервер |
| `DAAS_SSE_RETENTION_HOURS` | int | `24` | core | сколько хранить SSE-строки outbox |
| `DAAS_SSE_CLEAN_INTERVAL_SEC` | int | `3600` | core | период SweepPublishedOnce |
| `DAAS_SSE_HEARTBEAT_SEC` | int | `15` | core | период heartbeat в потоке |
| `DAAS_JOB_HEARTBEAT_SEC` | int | `15` | analyzer | как часто писать `job.heartbeat_at` |
| `DAAS_JOB_STALE_AFTER_SEC` | int | `90` | core | heartbeat старше этого считается зависшим |
| `DAAS_JOB_REAPER_INTERVAL_SEC` | int | `60` | core | период reaper |
| `DAAS_JOB_MAX_ATTEMPTS` | int | `5` | core, analyzer | потолок `job.attempt` |
| `DAAS_RABBIT_PREFETCH_LLM` | int | `1` | analyzer | prefetch очередей init, update, reanalyze, diagnose |
| `DAAS_RABBIT_PREFETCH_INDEX` | int | `4` | analyzer, core | prefetch index и resolve |
| `DAAS_RABBIT_HEARTBEAT_SEC` | int | `30` | core, analyzer | AMQP heartbeat |
| `DAAS_RABBIT_CONSUMER_TIMEOUT_MS` | int | `1800000` | RabbitMQ | consumer_timeout политики, страховка |
| `DAAS_RRF_K` | int | `60` | core | константа RRF |
| `DAAS_RRF_DENSE_LIMIT` | int | `40` | core | глубина dense-списка |
| `DAAS_RRF_SPARSE_LIMIT` | int | `40` | core | глубина sparse-списка |
| `DAAS_SEARCH_LIMIT` | int | `20` | core | размер выдачи по умолчанию, клиент может передать 1..50 |
| `DAAS_IMPACT_DEPTH` | int | `3` | core | глубина BFS impact_analysis |
| `DAAS_EMBEDDING_DIM` | int | `1024` | analyzer, mock, bridge | контроль размерности, другое значение процесс не принимает и завершается при старте |
| `DAAS_DOC_CHUNK_MAX_CHARS` | int | `1500` | analyzer | максимум символов doc-чанка |
| `DAAS_CODE_CHUNK_MAX_LINES` | int | `200` | analyzer | максимум строк code-чанка |
| `DAAS_PUBLIC_BASE_URL` | url | `http://localhost:8080` | core, frontend | внешний origin Nginx |
| `DAAS_CORE_HTTP_ADDR` | string | `:8080` | core | адрес HTTP core внутри контейнера |
| `DAAS_MCP_HTTP_ADDR` | string | `:8080` | mcp | адрес MCP внутри контейнера |
| `DAAS_MCP_CORE_BASE_URL` | url | `http://core:8080` | mcp | core, который зовёт MCP |
| `DAAS_CORE_URL` | url | `http://core:8080` | ci-runner, ci-emulator | core для CI |
| `VITE_API_BASE_URL` | string | `/api/v1` | frontend | префикс API в браузере, собирается в статику |
| `DAAS_BRIDGE_DIR` | string | `/bridge` | bridge | корень файловой очереди внутри контейнера |
| `DAAS_BRIDGE_POLL_MS` | int | `500` | bridge | период опроса inbox |
| `DAAS_BRIDGE_EMBEDDING_MODE` | string | `deterministic` | bridge | `deterministic` или `remote` |
| `DAAS_BRIDGE_HTTP_ADDR` | string | `:8091` | bridge | адрес HTTP моста |
| `DAAS_LLM_MOCK_ADDR` | string | `:8090` | llm-mock | адрес мока |
| `DAAS_LLM_MOCK_FIXTURES` | string | `/fixtures` | llm-mock | каталог фикстур |
| `DAAS_CI_EMULATOR_ADDR` | string | `:8092` | ci-emulator | адрес эмулятора CI |
| `DAAS_SERVICE_ID` | string | пусто | ci-runner | UUID сервиса в job CI |
| `DAAS_TARGET_BRANCH` | string | пусто | ci-runner | ветка, на которой job имеет право работать; пусто значит брать `target_branch` из GET сервиса |
| `DAAS_LOG_LEVEL` | string | `info` | все | `debug`, `info`, `warn`, `error` |

При старте каждый процесс проверяет только свои переменные. Чужие может не читать. Отсутствие обязательной переменной - выход с кодом 1 и одной строкой JSON-лога `CONFIG_INVALID`, без значения секрета.

Обязательные при старте core: `DAAS_DATABASE_URL`, `DAAS_MIGRATOR_DATABASE_URL`, `DAAS_RABBITMQ_URL`, `DAAS_QDRANT_URL`, `DAAS_TOKEN_ENCRYPTION_KEY` (декодится в 32 байта).

Обязательные при старте analyzer: `DAAS_ANALYZER_DATABASE_URL`, `DAAS_RABBITMQ_URL`, `DAAS_QDRANT_URL`, `DAAS_LLM_PROVIDER`. При `real` ещё `DAAS_LLM_API_KEY` и `DAAS_LLM_BASE_URL`.

`DAAS_LLM_RPM=0` разрешён только если provider не `real`. Для `real` ноль заменяется на отказ старта `CONFIG_INVALID`.
