# daas-infra

Documentation as a Service: локальный compose, моки, демо-сервисы и комплект спецификаций.

Читать с [docs/README.md](docs/README.md). Текущая фаза и режим моделей: [docs/PROJECT_STATE.md](docs/PROJECT_STATE.md). Контракты HTTP, очередей и JSON Schema: [docs/contracts](docs/contracts). Проверки CI и spec.lock: [docs/ci.md](docs/ci.md).

Секреты в репозиторий не кладут. Пример переменных: [.env.example](.env.example). Описание полей: [docs/config/env.md](docs/config/env.md).

## Что уже работает

На этом срезе проверяется комплект спеки. Workflow [.github/workflows/docs.yml](.github/workflows/docs.yml) и те же команды локально гоняют:

- OpenAPI Redocly для [daas-core](docs/contracts/openapi/daas-core.yaml) и [llm-bridge](docs/contracts/openapi/llm-bridge.yaml);
- AsyncAPI для [daas-rabbitmq](docs/contracts/asyncapi/daas-rabbitmq.yaml);
- примеры JSON Schema Draft 2020-12;
- применение [docs/data/postgres-ddl.sql](docs/data/postgres-ddl.sql) на PostgreSQL 16;
- Mermaid, относительные ссылки, длинные тире, маркеры незавершённости и шаблоны секретов;
- сверку [docs/backlog.md](docs/backlog.md) со сборкой из yaml;
- пути фикстур мока и sha демо-репозиториев;
- трассировку AC к задачам и тегу спеки: `python3 scripts/check_traceability.py`.

Критерий [AC-INFRA-004](docs/acceptance/infra.md) закрывает проверка `.env`: в дереве репозитория нет файлов `.env`, кроме корневого `.env.example`, ключ `DAAS_LLM_API_KEY` пустой, пароли равны `change-me`. Критерий [AC-INFRA-020](docs/acceptance/infra.md) закрывает [scripts/check_fixture_refs.py](scripts/check_fixture_refs.py): путь есть в каталоге ключа, `end_line` не больше числа строк, JSON проходит схему.

Стенд Compose поднимает Postgres 16, Qdrant v1.12.5, RabbitMQ 4.4.2 и Nginx 1.27. Спека: [docs/specs/daas-infra/compose.md](docs/specs/daas-infra/compose.md). Контракт очередей: [docs/contracts/asyncapi/daas-rabbitmq.yaml](docs/contracts/asyncapi/daas-rabbitmq.yaml).

## Запуск

Рядом с этим репозиторием лежат каталоги приложений. Compose собирает их как `../daas-core`, `../daas-analyzer`, `../daas-frontend`, `../daas-mcp`. На MacBook это обычно `~/Projects/daas/`. Каталог моста на этой машине: `~/Projects/daas/bridge`, его задаёт `DAAS_BRIDGE_HOST_DIR`. По умолчанию мост смотрит в `./.bridge`.

```text
daas-infra/
daas-core/
daas-analyzer/
daas-frontend/
daas-mcp/
daas-ci-runner/
bridge/
```

`daas-ci-runner` в compose не входит: это CLI. В профиле test вместо него отвечает `ci-emulator`.

Секреты не коммитятся. Локальный файл:

```bash
cp .env.example .env
```

Базовый профиль без мока и демо. Снаружи опубликованы порт `8080` у Nginx и порт `15672` у RabbitMQ management. Остальные порты видны только в сети `daas`.

```bash
docker compose up -d
curl -fsS http://127.0.0.1:8080/healthz
```

Ответ `/healthz` - `ok`, код 200. Его отдаёт сам Nginx. Пока каталогов приложений нет, достаточно инфраструктуры:

```bash
docker compose up -d postgres qdrant rabbitmq nginx
```

`/api/` уходит в `core:8080` и сохраняет URI. `GET /api/healthz` попадает в `core:8080/healthz`. `/mcp/` уходит в `mcp:8080`, `GET /mcp/healthz` в `mcp:8080/healthz`. `GET /` уходит во `frontend:8080`. `location /internal/` отвечает 404 и стоит раньше `location /`, поэтому git-credential не попадает в UI. Для `/api/v1/events` выключена буферизация и `proxy_read_timeout` равен 3600s.

Профиль test добавляет llm-mock, llm-bridge, ci-emulator и процессы demo-a, demo-b, demo-c. Он задаёт `DAAS_PROFILE=test`, `DAAS_CLOCK_NOW=2026-12-02T00:00:00Z` и оставляет `DAAS_STALE_AFTER_DAYS=90`. `DAAS_LLM_MAX_CONCURRENCY` остаётся 2. Файл `deploy/nginx-bridge.conf` монтируется только этой командой: `location = /bridge/healthz` идёт на `llm-bridge:8091/healthz`, а `/bridge/` сохраняет URI.

```bash
bash scripts/compose-test.sh up -d
```

Перед первым профилем test скрипт вызывает [scripts/init-demo-repos.sh](scripts/init-demo-repos.sh), если ещё нет `.demo-work`. Analyzer монтирует `./.demo-work` в `/demo` на запись. Каталог `demo-services/` в контейнер не монтируется. Мост получает `${DAAS_BRIDGE_HOST_DIR:-./.bridge}` в `/bridge`.

`llm-mock` отвечает на `POST /v1/chat/completions` и `POST /v1/embeddings`. Ключ авторизации не проверяется. Фикстура выбирается по `response_format.json_schema.name` и заголовку `X-Daas-Fixture-Key`. Заголовок `X-Daas-Mock-Error` и очередь `POST /__mock/script` задают один сбой. `DELETE /__mock/script` очищает очередь. `GET /__mock/script` показывает оставшиеся элементы. Эмбеддинг считается детерминированным алгоритмом из [docs/data/qdrant.md](docs/data/qdrant.md), размерность 1024. Каталог фикстур смонтирован в `/fixtures`. Внутри сети `daas` порты такие: llm-mock `8090`, llm-bridge `8091`, ci-emulator `8092`, demo-a и demo-b `8080`, demo-c `9090`. Наружу они не публикуются.

Локально без compose:

```bash
cd mocks/llm-mock
DAAS_LLM_MOCK_FIXTURES="$PWD/fixtures" DAAS_LLM_MOCK_ADDR=:8090 python3 app.py
```

`llm-bridge` и `ci-emulator` в этом срезе отвечают на `GET /healthz`. Очередь моста и `POST /emulate/push` делают задачи T-INFRA-004 и T-INFRA-006. Демо A, B и C отдают файл `/srv/healthz` телом `ok`.

Остановить стенд: `docker compose --profile test down`. Тома Postgres, Qdrant и RabbitMQ при `down` без `-v` сохраняются.

Статическая сверка лимитов, healthcheck, маршрутов и очередей: `python3 scripts/check_compose.py`.

## Структура репозитория

- `docs/` - спецификация, критерии приёмки, статусы задач в `docs/status/`.
- `docs/contracts/` - контракты: OpenAPI, AsyncAPI, схемы LLM и MCP.
- `compose.yaml` - стенд: данные, Nginx, приложения и профиль test.
- `deploy/` - init Postgres, конфиг Nginx, definitions RabbitMQ, health-процесс профиля test.
- `demo-services/` - исходники демо без истории git.
- `mocks/llm-mock/` - процесс мока и фикстуры ответов модели.
- `mocks/llm-bridge/`, `mocks/ci-emulator/` - процессы профиля test, пока с ответом на `/healthz`.
- `scripts/` - локальные проверки, сборка бэклога, init демо-репозиториев, запуск профиля test.
- `.github/workflows/docs.yml` - контракты, тесты мока и сборка образов.

## Слои

Слои стенда:

- край: Nginx, единственный HTTP наружу, порт `8080`;
- данные: Postgres, Qdrant, RabbitMQ, сеть `daas`;
- приложения: core, analyzer, frontend, mcp, сборка из соседних репозиториев;
- профиль test: llm-mock, llm-bridge, ci-emulator, demo-a, demo-b, demo-c.

Пределы памяти заданы одним ключом `deploy.resources.limits.memory`: базовый профиль 3584m, профиль test сверху 512m. Числа: [docs/adr/0039-compose-memory.md](docs/adr/0039-compose-memory.md).

Продуктовый код сервисов лежит в соседних репозиториях. Зависимости у них одни и те же, см. [docs/engineering-standards.md](docs/engineering-standards.md):

```text
handler (HTTP, очередь, CLI, MCP tool)
  -> service / use case
    -> repository или внешний клиент
domain-модель не импортирует транспорт и драйвер хранилища
```

В этом репозитории слои такие:

- контракт: `docs/contracts`;
- стенд: `compose.yaml` и `deploy/`;
- проверка: `scripts` и workflow `docs.yml`;
- llm-mock: handler `mocks/llm-mock/app.py` вызывает каталог фикстур, очередь скрипта и расчет эмбеддинга, доменные модули не импортируют FastAPI;
- фикстуры мока: `mocks/llm-mock/fixtures`;
- демо-код, на который ссылаются фикстуры: `demo-services`.

## Локальные проверки

Нужны Python 3.12, Node.js 22, клиент `psql` и PostgreSQL 16. В CI это сервис `postgres:16`, пользователь `daas`, пароль `change-me`, база `daas`. Роли `daas_migrator`, `daas_core` и `daas_analyzer` создаются до DDL.

```bash
python3 -m pip install jsonschema pyyaml
npm install --no-save @redocly/cli@1 @asyncapi/cli@2 mermaid@11 jsdom@25

npx redocly lint docs/contracts/openapi/daas-core.yaml
npx redocly lint docs/contracts/openapi/llm-bridge.yaml
npx asyncapi validate docs/contracts/asyncapi/daas-rabbitmq.yaml

psql -h localhost -U daas -d daas -v ON_ERROR_STOP=1 \
  -c "CREATE ROLE daas_migrator LOGIN; CREATE ROLE daas_core LOGIN; CREATE ROLE daas_analyzer LOGIN;"
psql -h localhost -U daas -d daas -v ON_ERROR_STOP=1 -f docs/data/postgres-ddl.sql

python3 scripts/check_docs.py
python3 scripts/check_compose.py
python3 scripts/check_traceability.py
python3 scripts/render_backlog.py --check
python3 scripts/check_fixture_refs.py

work="$(mktemp -d)"
bash scripts/init-demo-repos.sh "$work"
diff -u docs/specs/demo-services/init-shas.txt "$work/init-shas.txt"

python3 scripts/test_doc_checks.py -v

python3 -m pip install -r mocks/llm-mock/requirements.txt \
  pytest pytest-cov ruff mypy httpx jsonschema pyyaml
python3 -m ruff format --check mocks/llm-mock mocks/llm-bridge mocks/ci-emulator tests
python3 -m ruff check mocks/llm-mock mocks/llm-bridge mocks/ci-emulator tests
(cd mocks/llm-mock && python3 -m mypy)
python3 -m pytest mocks/llm-mock/tests tests/integration tests/contract \
  --cov=app --cov=catalog --cov=config --cov=embedding \
  --cov=logsetup --cov=mockscript --cov=responses \
  --cov-fail-under=80
docker compose -p daas --profile test config
```

`scripts/test_doc_checks.py` проверяет, что скрипт реально ловит битую ссылку, длинное тире, невалидную схему Draft 2020-12, лишний `.env`, заполненный ключ, слишком большой `end_line` и путь фикстуры, которого нет в демо.

Пароль для `psql`: `PGPASSWORD=change-me`. Команды DDL рассчитаны на пустую базу, как в CI.

## Переменные окружения

Локальный файл `.env` в git не входит. В [.env.example](.env.example) поле `DAAS_LLM_API_KEY` пустое, пароли Postgres и RabbitMQ равны `change-me`, а `DAAS_TOKEN_ENCRYPTION_KEY` - публичный пример длины: 32 нулевых байта в base64, не секрет. Список переменных: [docs/config/env.md](docs/config/env.md).
