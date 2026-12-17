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

Compose postgres, qdrant, rabbitmq и nginx описывает задача T-INFRA-001. Образы приложений собираются из соседних репозиториев.

## Структура репозитория

- `docs/` - спецификация, критерии приёмки, статусы задач в `docs/status/`.
- `docs/contracts/` - контракты: OpenAPI, AsyncAPI, схемы LLM и MCP.
- `demo-services/` - исходники демо без истории git.
- `mocks/llm-mock/fixtures/` - фикстуры ответов модели.
- `scripts/` - локальные проверки, сборка бэклога, init демо-репозиториев.
- `.github/workflows/docs.yml` - те же проверки в CI.

## Слои

Продуктовый код сервисов лежит в соседних репозиториях. Зависимости у них одни и те же, см. [docs/engineering-standards.md](docs/engineering-standards.md):

```text
handler (HTTP, очередь, CLI, MCP tool)
  -> service / use case
    -> repository или внешний клиент
domain-модель не импортирует транспорт и драйвер хранилища
```

В этом репозитории слои такие:

- контракт: `docs/contracts`;
- проверка: `scripts` и workflow `docs.yml`;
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
python3 scripts/check_traceability.py
python3 scripts/render_backlog.py --check
python3 scripts/check_fixture_refs.py

work="$(mktemp -d)"
bash scripts/init-demo-repos.sh "$work"
diff -u docs/specs/demo-services/init-shas.txt "$work/init-shas.txt"

python3 scripts/test_doc_checks.py -v
```

`scripts/test_doc_checks.py` проверяет, что скрипт реально ловит битую ссылку, длинное тире, невалидную схему Draft 2020-12, лишний `.env`, заполненный ключ, слишком большой `end_line` и путь фикстуры, которого нет в демо.

Пароль для `psql`: `PGPASSWORD=change-me`. Команды DDL рассчитаны на пустую базу, как в CI.

## Переменные окружения

Локальный файл `.env` в git не входит. В [.env.example](.env.example) поле `DAAS_LLM_API_KEY` пустое, пароли Postgres и RabbitMQ равны `change-me`, а `DAAS_TOKEN_ENCRYPTION_KEY` - публичный пример длины: 32 нулевых байта в base64, не секрет. Список переменных: [docs/config/env.md](docs/config/env.md).
