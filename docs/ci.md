# CI и закрепление спеки

Мёрдж в основную ветку только при зелёном CI. Защиту ветки включает владелец: обязательные проверки - все job workflow этого репозитория.

## spec.lock

В корне каждого репозитория, кроме самого `daas-infra`, лежит файл `spec.lock`:

```text
repo=https://github.com/t1menar/daas-infra.git
tag=spec-v1.0
```

Пока тега нет, вторая строка заменяется на `sha=<полный sha коммита спеки>`, и job `contracts` обязан падать, если в файле одновременно нет ни `tag=`, ни `sha=`. После появления тега допустим только `tag=`. Обновление пина - отдельный PR, в котором правится `spec.lock` и при необходимости код.

CI делает `actions/checkout` репозитория спеки на этот tag или sha в каталог `spec/`.

## Что сравнивается

| Репозиторий | Сравнение |
| --- | --- |
| daas-core | `migrations/000001_init.up.sql` побайтно равен `spec/docs/data/postgres-ddl.sql` после удаления строк `BEGIN;` и `COMMIT;`. Файл `contracts/routes.txt` (строки `METHOD /path`) равен списку путей OpenAPI `spec/docs/contracts/openapi/daas-core.yaml`. |
| daas-ci-runner | `testdata/update.json` проходит схему компонента `UpdateRequest` из того же OpenAPI. |
| daas-analyzer | каталог `src/daas_analyzer/prompts` побайтно равен `spec/docs/analyzer/prompts`. Пример `testdata/project_map.json` проходит `spec/docs/contracts/llm/project_map.schema.json`. |
| daas-mcp | файлы `src/daas_mcp/schemas/*.json` побайтно равны `spec/docs/contracts/mcp/*.json` с теми же именами. |
| daas-frontend | строки вида `` `/api/v1/...` `` в `src/api/client.ts` есть среди путей OpenAPI. Лишняя строка пути, которой нет в OpenAPI, роняет job. |
| daas-infra | свой workflow ниже, без spec.lock: спека и есть этот репозиторий. |

Скрипт сравнения в каждом репозитории называется `scripts/check-contracts.sh` и вызывает `diff` и `python3`. Его добавляет задача CI этого репозитория, этап S0.

## Образ

```yaml
- uses: docker/setup-qemu-action@v3
- uses: docker/setup-buildx-action@v3
- run: docker buildx build --platform linux/amd64,linux/arm64 --output type=cacheonly .
```

Push в реестр CI не делает.

## Проверки daas-infra

Workflow `.github/workflows/docs.yml`:

1. `npx @redocly/cli lint` для обоих OpenAPI.
2. `npx @asyncapi/cli validate` для AsyncAPI.
3. Примеры JSON Schema проходят Draft 2020-12.
4. `docs/data/postgres-ddl.sql` применяется на сервисе `postgres:16`.
5. `python3 scripts/check_docs.py` проверяет Mermaid, относительные ссылки, длинные тире, маркеры незавершённости и шаблоны секретов.
6. `python3 scripts/render_backlog.py --check` сверяет `docs/backlog.md` с результатом сборки из `docs/backlog.yaml`. Файл markdown руками не правят.
7. `python3 scripts/check_fixture_refs.py` сверяет пути фикстур с файлами `demo-services`. `scripts/init-demo-repos.sh` во временном каталоге даёт те же sha, что `docs/specs/demo-services/init-shas.txt`.
8. `python3 scripts/check_traceability.py` (проверка трассировки AC к задачам и тегу спеки; тег берётся из git).

Локальный запуск тот же: `python3 scripts/check_docs.py` и `python3 scripts/check_traceability.py`.
