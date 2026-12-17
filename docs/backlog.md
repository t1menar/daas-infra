# Бэклог

Поле **Модель** - это `model_tier`, класс работы. С 2026-12-17 03:52 и до отдельной отмены TwoAndEight новые и продолженные агенты T1-T4 запускаются на `grok-4.7` с параметрами `{"reasoning_effort":"xhigh","context":"500k"}`. Поле в таблице при этом не меняют: после отмены оно снова выбирает матрицу Claude из [engineering-standards.md](engineering-standards.md), раздел 14. С 90% недельного лимита новые запуски не делаются, если оркестратор записал эту долю.

Срока нет. Список ниже полный, его не сокращают ради скорости. Одновременно не больше 4 агентов, чтобы изменения оставались согласованными. Волна ждёт, пока предыдущая влита. `depends_on` соблюдается и внутри волны: задача не стартует, пока не влиты задачи из её списка, даже если номер волны тот же. Так `T-CORE-018` в волне 8 ждёт `T-AN-010`.

Статус, PR и sha сюда пишет Разработчик после мёрджа. Cloud agent пишет их в PR и в `docs/status/<TASK-ID>.md`.

Номер GitHub issue лежит в поле `issue` и попадает в колонку Issue. Поле заполняет [../scripts/create-issues.py](../scripts/create-issues.py).

DoD каждой задачи включает README сервиса и сверку контракта с `docs/contracts`. У задачи есть хотя бы один AC-ID.

Этот файл собран [../scripts/render_backlog.py](../scripts/render_backlog.py) из [backlog.yaml](backlog.yaml). Его не правят руками: CI сравнивает сборку с файлом.

```mermaid
flowchart LR
  W0["Волна 0: T-INFRA-000, T-CORE-000, T-AN-000, T-FE-000"]
  W1["Волна 1: T-CI-000, T-MCP-000"]
  W0 --> W1
  W2["Волна 2: T-INFRA-001, T-CORE-001, T-AN-001, T-FE-001"]
  W1 --> W2
  W3["Волна 3: T-INFRA-002, T-CORE-002, T-CORE-010, T-AN-003"]
  W2 --> W3
  W4["Волна 4: T-CORE-004, T-CORE-003, T-AN-002, T-AN-004"]
  W3 --> W4
  W5["Волна 5: T-CORE-005, T-CORE-011, T-AN-005, T-AN-006"]
  W4 --> W5
  W6["Волна 6: T-AN-007, T-CORE-007, T-CORE-006, T-FE-002"]
  W5 --> W6
  W7["Волна 7: T-AN-008, T-AN-009, T-CORE-008, T-FE-003"]
  W6 --> W7
  W8["Волна 8: T-AN-010, T-AN-011, T-FE-004, T-CORE-018"]
  W7 --> W8
  W9["Волна 9: T-AN-012, T-AN-013, T-FE-006, T-FE-008"]
  W8 --> W9
  W10["Волна 10: T-CORE-013, T-CORE-014, T-CI-001, T-AN-014"]
  W9 --> W10
  W11["Волна 11: T-CORE-015, T-AN-015, T-AN-016, T-CI-002"]
  W10 --> W11
  W12["Волна 12: T-CI-003, T-INFRA-006, T-CORE-017, T-FE-010"]
  W11 --> W12
  W13["Волна 13: T-CORE-016, T-AN-017, T-MCP-001, T-MCP-002"]
  W12 --> W13
  W14["Волна 14: T-FE-005, T-MCP-003, T-FE-012, T-FE-009"]
  W13 --> W14
  W15["Волна 15: T-CORE-019, T-CORE-020, T-CORE-021, T-CORE-022"]
  W14 --> W15
  W16["Волна 16: T-AN-021, T-CORE-024, T-AN-019, T-FE-011"]
  W15 --> W16
  W17["Волна 17: T-INFRA-007, T-INFRA-008, T-INFRA-009, T-INFRA-004"]
  W16 --> W17
  W18["Волна 18: T-INFRA-005, T-E2E-001, T-E2E-002, T-E2E-003"]
  W17 --> W18
  W19["Волна 19: T-E2E-004, T-FE-007"]
  W18 --> W19
```

## S0. CI

| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-INFRA-000 | [#3](https://github.com/t1menar/daas-infra/issues/3) | CI проверок спеки daas-infra | daas-infra | 0 | T4 | done | https://github.com/t1menar/daas-infra/pull/83 | 9cc0d6d5a5448a6459ab454415a7ff5785116f25 |
| T-CORE-000 | [#4](https://github.com/t1menar/daas-infra/issues/4) | CI daas-core | daas-core | 0 | T4 | done | https://github.com/t1menar/daas-core/pull/1 | 20aa4d3f6cf539291d9219296449666234c7910b |
| T-AN-000 | [#5](https://github.com/t1menar/daas-infra/issues/5) | CI daas-analyzer | daas-analyzer | 0 | T4 | done | https://github.com/t1menar/daas-analyzer/pull/1 | f8fc26fcbfaa8d75095723a9bfa2efb81478dfe2 |
| T-FE-000 | [#6](https://github.com/t1menar/daas-infra/issues/6) | CI daas-frontend | daas-frontend | 0 | T4 | done | https://github.com/t1menar/daas-frontend/pull/1 | 3ef424cbed10942c4334c7b7a3c9c6f302cec76f |
| T-CI-000 | [#7](https://github.com/t1menar/daas-infra/issues/7) | CI daas-ci-runner | daas-ci-runner | 1 | T4 | done | https://github.com/t1menar/daas-ci-runner/pull/1 | a26441d57b5ded32145c9118a8f2769c59d31dcc |
| T-MCP-000 | [#8](https://github.com/t1menar/daas-infra/issues/8) | CI daas-mcp | daas-mcp | 1 | T4 | done | https://github.com/t1menar/daas-mcp/pull/1 | d816ec52c8917716376fa0840757e7e18e2b8944 |

### T-INFRA-000. CI проверок спеки daas-infra

Workflow docs.yml гоняет OpenAPI, AsyncAPI, JSON Schema, DDL, Mermaid, ссылки и запрещённые символы. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [ci.md](ci.md)

AC: AC-INFRA-004, AC-INFRA-020

Зависит от волны: нет

### T-CORE-000. CI daas-core

Lint, unit, образ amd64 и arm64, spec.lock и сверка DDL с routes.txt. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [ci.md](ci.md), [specs/daas-core/packages.md](specs/daas-core/packages.md)

AC: AC-CORE-052

Зависит от волны: нет

### T-AN-000. CI daas-analyzer

Lint, unit, образ на две архитектуры, сверка промптов с тегом спеки. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [ci.md](ci.md), [specs/daas-analyzer/packages.md](specs/daas-analyzer/packages.md)

AC: AC-ANALYZER-042

Зависит от волны: нет

### T-FE-000. CI daas-frontend

Lint, unit, образ, пути клиента есть в OpenAPI закреплённого тега. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [ci.md](ci.md), [specs/daas-frontend/overview.md](specs/daas-frontend/overview.md)

AC: AC-FRONTEND-034

Зависит от волны: нет

### T-CI-000. CI daas-ci-runner

Lint, unit, образ, testdata/update.json проходит схему UpdateRequest. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [ci.md](ci.md), [specs/daas-ci-runner/overview.md](specs/daas-ci-runner/overview.md)

AC: AC-CIRUNNER-012

Зависит от волны: T-INFRA-000, T-CORE-000, T-AN-000, T-FE-000

### T-MCP-000. CI daas-mcp

Lint, unit, образ, схемы инструментов совпадают с docs/contracts/mcp на теге. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [ci.md](ci.md), [specs/daas-mcp/overview.md](specs/daas-mcp/overview.md)

AC: AC-MCP-011

Зависит от волны: T-INFRA-000, T-CORE-000, T-AN-000, T-FE-000

## S1. Вертикальный MVP

| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-INFRA-001 | [#9](https://github.com/t1menar/daas-infra/issues/9) | Compose Postgres, Qdrant, RabbitMQ и Nginx | daas-infra | 2 | T4 | done | https://github.com/t1menar/daas-infra/pull/87 | 3d84355f735bb8e47cf2e0d44eaccb0b86e23939 |
| T-CORE-001 | [#10](https://github.com/t1menar/daas-infra/issues/10) | Каркас core | daas-core | 2 | T4 | done | https://github.com/t1menar/daas-core/pull/2 | 95a9aa581a95ff3e3528d59a38dff783fa8d9282 |
| T-AN-001 | [#11](https://github.com/t1menar/daas-infra/issues/11) | Каркас analyzer | daas-analyzer | 2 | T4 | done | https://github.com/t1menar/daas-analyzer/pull/2 | 51079519f556ada1ddbe46b1e6d93b4c52fc435f |
| T-FE-001 | [#12](https://github.com/t1menar/daas-infra/issues/12) | Каркас frontend | daas-frontend | 2 | T4 | done | https://github.com/t1menar/daas-frontend/pull/2 | 45b4c3f5a1dd8652800e056f63b0838b4e68957f |
| T-INFRA-002 | [#13](https://github.com/t1menar/daas-infra/issues/13) | Профиль test и llm-mock | daas-infra | 3 | T3 | done | https://github.com/t1menar/daas-infra/pull/89 | 7d9d905721db46b335baaa8d2779d2250e1b8b4f |
| T-CORE-002 | [#14](https://github.com/t1menar/daas-infra/issues/14) | Миграции PostgreSQL | daas-core | 3 | T3 | done | https://github.com/t1menar/daas-core/pull/3 | ed8f4622974c2a6e4e5e0805b5d24524c65c47a7 |
| T-CORE-010 | [#15](https://github.com/t1menar/daas-infra/issues/15) | Конверт ошибок | daas-core | 3 | T3 | done | https://github.com/t1menar/daas-core/pull/4 | 6afe70c7b8c3e410101c8979227df1c9d9d9e1cd |
| T-AN-003 | [#16](https://github.com/t1menar/daas-infra/issues/16) | Детерминированные эмбеддинги | daas-analyzer | 3 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/3 | a7e2263e3f31ab5c89cefa8eb86ec8a91f206f7c |
| T-CORE-004 | [#17](https://github.com/t1menar/daas-infra/issues/17) | API тенантов | daas-core | 4 | T3 | done | https://github.com/t1menar/daas-core/pull/6 | d9c9407621cb35954f417da13455c38e07b8c95f |
| T-CORE-003 | [#18](https://github.com/t1menar/daas-infra/issues/18) | Шифрование deploy-токена | daas-core | 4 | T2 | done | https://github.com/t1menar/daas-core/pull/5 | 2a521da8a7cab9283b8228b42a8ba7124fac31bf |
| T-AN-002 | [#19](https://github.com/t1menar/daas-infra/issues/19) | Клиент LLM, ретраи и fallback | daas-analyzer | 4 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/4 | 29969559ca1a9dc179c1ff7e4b406bcf2c5ff4e1 |
| T-AN-004 | [#20](https://github.com/t1menar/daas-infra/issues/20) | Git clone, ветка и archived | daas-analyzer | 4 | T3 | done | https://github.com/t1menar/daas-analyzer/pull/5 | aaa0e7d549c37b5d4235a63fcfaaae731224bd84 |
| T-CORE-005 | [#21](https://github.com/t1menar/daas-infra/issues/21) | Создание сервиса и job init | daas-core | 5 | T3 | done | https://github.com/t1menar/daas-core/pull/7 | 70f90a8adb14c149fc3535fd2b721a4c78213297 |
| T-CORE-011 | [#22](https://github.com/t1menar/daas-infra/issues/22) | Диспетчер outbox | daas-core | 5 | T2 | done | https://github.com/t1menar/daas-core/pull/8 | 85a610263ba2c0e6659865ffbb10feb08af026a4 |
| T-AN-005 | [#23](https://github.com/t1menar/daas-infra/issues/23) | Tree-sitter экстракторы | daas-analyzer | 5 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/6 | e505af396abfbc5cded83b1a60b172dc2a1ade17 |
| T-AN-006 | [#24](https://github.com/t1menar/daas-infra/issues/24) | Чекпоинты шагов | daas-analyzer | 5 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/7 | ba67bebaf3f328fb5a014ee4e8e2dfa4a3e7725a |
| T-AN-007 | [#25](https://github.com/t1menar/daas-infra/issues/25) | Шаг project_map | daas-analyzer | 6 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/8 | 193967980efc6c0b4561cf8f70c8e0a15c0accba |
| T-CORE-007 | [#26](https://github.com/t1menar/daas-infra/issues/26) | Чтение разделов | daas-core | 6 | T3 | done | https://github.com/t1menar/daas-core/pull/10 | e9c24a0fcbbcc1b65fe4a8575f0509678ae79da6 |
| T-CORE-006 | [#27](https://github.com/t1menar/daas-infra/issues/27) | Чтение паспорта | daas-core | 6 | T3 | done | https://github.com/t1menar/daas-core/pull/9 | 1c907dd19e7a47cd56cf86217cdc9b015db35fd5 |
| T-FE-002 | [#28](https://github.com/t1menar/daas-infra/issues/28) | Селектор и форма тенанта | daas-frontend | 6 | T3 | done | https://github.com/t1menar/daas-frontend/pull/3 | 0ad56c2068450a7d6e33309d90bc1b84467f2292 |
| T-AN-008 | [#29](https://github.com/t1menar/daas-infra/issues/29) | Шаг modules | daas-analyzer | 7 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/9 | c657c2550940a172913912bdb1b2065851c05d05 |
| T-AN-009 | [#30](https://github.com/t1menar/daas-infra/issues/30) | Шаг api | daas-analyzer | 7 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/10 | 4cdc79eebeaffdb5d4188ebf511708353308953a |
| T-CORE-008 | [#31](https://github.com/t1menar/daas-infra/issues/31) | Сборка графа | daas-core | 7 | T2 | done | https://github.com/t1menar/daas-core/pull/11 | 7c614321c227aae56462b03b44da42e3308a34ed |
| T-FE-003 | [#32](https://github.com/t1menar/daas-infra/issues/32) | Форма добавления сервиса | daas-frontend | 7 | T3 | done | https://github.com/t1menar/daas-frontend/pull/4 | a6be2c6fa5d22e20f5c27dd287b8ea518bda3428 |
| T-AN-010 | [#33](https://github.com/t1menar/daas-infra/issues/33) | Шаг integrations | daas-analyzer | 8 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/11 | 3be8e584c0357b7c0a2cb612b009a81963a005f0 |
| T-AN-011 | [#34](https://github.com/t1menar/daas-infra/issues/34) | Шаг documentation | daas-analyzer | 8 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/12 | e63b431dd30bf37273ce38218358970f1647d10f |
| T-FE-004 | [#35](https://github.com/t1menar/daas-infra/issues/35) | Холст графа ELK | daas-frontend | 8 | T2 | done | https://github.com/t1menar/daas-frontend/pull/5 | 9233e7cdb991f7c8adc38497feb642fc7ca2b417 |
| T-CORE-018 | [#60](https://github.com/t1menar/daas-infra/issues/60) | Резолвер отпечатков | daas-core | 8 | T2 | done | https://github.com/t1menar/daas-core/pull/12 | 71cf2266c952869e666eed857f0444edf7f79a36 |
| T-AN-012 | [#37](https://github.com/t1menar/daas-infra/issues/37) | Шаг chunks и запись Qdrant | daas-analyzer | 9 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/13 | 7eec8708a20debb8c39d76bf47509297cf84f51d |
| T-AN-013 | [#38](https://github.com/t1menar/daas-infra/issues/38) | Потребитель очереди init | daas-analyzer | 9 | T2 | done | https://github.com/t1menar/daas-analyzer/pull/14 | 22f0eae04585322e1c3ed8c00017e85e290e9f4c |
| T-FE-006 | [#39](https://github.com/t1menar/daas-infra/issues/39) | Панель документации | daas-frontend | 9 | T3 | done | https://github.com/t1menar/daas-frontend/pull/6 | 20e6890d8873a8a05f30f155ffa67adacea0425e |
| T-FE-008 | [#40](https://github.com/t1menar/daas-infra/issues/40) | Проверка Mermaid | daas-frontend | 9 | T3 | done | https://github.com/t1menar/daas-frontend/pull/7 | ef6ae0e6b91b5d816a27f32dcd086c371ad844ea |

### T-INFRA-001. Compose Postgres, Qdrant, RabbitMQ и Nginx

Поднимается здоровый стек, /healthz отвечает, /api и /mcp маршрутизируются. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-infra/compose.md](specs/daas-infra/compose.md)

AC: AC-INFRA-001, AC-INFRA-003, AC-INFRA-013

Зависит от волны: T-CI-000, T-MCP-000

### T-CORE-001. Каркас core

Модуль Go, slog, healthz и readyz, конфиг падает без обязательных env. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/overview.md](specs/daas-core/overview.md), [specs/daas-core/config.md](specs/daas-core/config.md)

AC: AC-CORE-053

Зависит от волны: T-CI-000, T-MCP-000

### T-AN-001. Каркас analyzer

Пакет Python, structlog, healthz, отказ если нет schema_migrations. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-analyzer/overview.md](specs/daas-analyzer/overview.md), [specs/daas-analyzer/config.md](specs/daas-analyzer/config.md)

AC: AC-ANALYZER-043, AC-ANALYZER-033

Зависит от волны: T-CI-000, T-MCP-000

### T-FE-001. Каркас frontend

Vite, React, strict TypeScript, пустой маршрут графа и клиент API. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/overview.md](specs/daas-frontend/overview.md), [specs/daas-frontend/config.md](specs/daas-frontend/config.md)

AC: AC-FRONTEND-035

Зависит от волны: T-CI-000, T-MCP-000

### T-INFRA-002. Профиль test и llm-mock

Мок отдаёт фикстуры по имени схемы, режимы ошибок и детерминированный вектор 1024. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/mocks/llm-mock.md](specs/mocks/llm-mock.md), [adr/0024-llm-provider-mock.md](adr/0024-llm-provider-mock.md), [adr/0048-demo-file-urls.md](adr/0048-demo-file-urls.md)

AC: AC-INFRA-002, AC-INFRA-005, AC-INFRA-006, AC-INFRA-014, AC-INFRA-016, AC-INFRA-018, AC-INFRA-019, AC-INFRA-021

Зависит от волны: T-INFRA-001, T-CORE-001, T-AN-001, T-FE-001

### T-CORE-002. Миграции PostgreSQL

golang-migrate применяет DDL спеки, тест сравнивает файлы после снятия BEGIN и COMMIT. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [data/postgres-ddl.sql](data/postgres-ddl.sql), [adr/0016-golang-migrate.md](adr/0016-golang-migrate.md)

AC: AC-CORE-054

Зависит от волны: T-INFRA-001, T-CORE-001, T-AN-001, T-FE-001

### T-CORE-010. Конверт ошибок

Любая ошибка HTTP имеет код, русское сообщение и details. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/errors.md](specs/daas-core/errors.md)

AC: AC-CORE-028, AC-CORE-044

Зависит от волны: T-INFRA-001, T-CORE-001, T-AN-001, T-FE-001

### T-AN-003. Детерминированные эмбеддинги

Функция dense и sparse совпадает с моком и не ходит в сеть. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [data/qdrant.md](data/qdrant.md)

AC: AC-ANALYZER-016

Зависит от волны: T-INFRA-001, T-CORE-001, T-AN-001, T-FE-001

### T-CORE-004. API тенантов

Создание и список тенантов, конфликт имени, секрет не возвращается. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/catalog.md](specs/daas-core/catalog.md)

AC: AC-CORE-001, AC-CORE-002, AC-CORE-041, AC-CORE-045

Зависит от волны: T-INFRA-002, T-CORE-002, T-CORE-010, T-AN-003

### T-CORE-003. Шифрование deploy-токена

AES-256-GCM, префикс версии, AAD равен id тенанта. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/crypto.md](specs/daas-core/crypto.md), [adr/0014-deploy-token-encryption.md](adr/0014-deploy-token-encryption.md), [adr/0046-git-credential-endpoint.md](adr/0046-git-credential-endpoint.md)

AC: AC-CORE-005, AC-CORE-051, AC-CORE-060, AC-CORE-061

Зависит от волны: T-INFRA-002, T-CORE-002, T-CORE-010, T-AN-003

### T-AN-002. Клиент LLM, ретраи и fallback

Три транспорта, затем FALLBACK, 401 без смены модели, ключ нормализуется. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0018-llm-retry-timeout-fallback.md](adr/0018-llm-retry-timeout-fallback.md), [adr/0033-api-key-normalization.md](adr/0033-api-key-normalization.md)

AC: AC-ANALYZER-007, AC-ANALYZER-008, AC-ANALYZER-021, AC-ANALYZER-023, AC-ANALYZER-027, AC-ANALYZER-030, AC-ANALYZER-031, AC-ANALYZER-034, AC-ANALYZER-036, AC-ANALYZER-052

Зависит от волны: T-INFRA-002, T-CORE-002, T-CORE-010, T-AN-003

### T-AN-004. Git clone, ветка и archived

ls-remote, default branch, API archived, daas-meta.json для file. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0019-target-branch.md](adr/0019-target-branch.md), [adr/0020-archived-and-last-commit.md](adr/0020-archived-and-last-commit.md), [adr/0046-git-credential-endpoint.md](adr/0046-git-credential-endpoint.md)

AC: AC-ANALYZER-020, AC-ANALYZER-024, AC-ANALYZER-025, AC-ANALYZER-026, AC-ANALYZER-047, AC-INFRA-022

Зависит от волны: T-INFRA-002, T-CORE-002, T-CORE-010, T-AN-003

### T-CORE-005. Создание сервиса и job init

POST сервиса пишет manual-поля, job queued и outbox job.init. Список по 100. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/catalog.md](specs/daas-core/catalog.md), [adr/0041-alias-tenant-scope.md](adr/0041-alias-tenant-scope.md)

AC: AC-CORE-003, AC-CORE-004, AC-CORE-031, AC-CORE-036, AC-CORE-042, AC-CORE-043

Зависит от волны: T-CORE-004, T-CORE-003, T-AN-002, T-AN-004

### T-CORE-011. Диспетчер outbox

Единственный публикатор читает pending и помечает published. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0010-outbox-ownership.md](adr/0010-outbox-ownership.md)

AC: AC-CORE-027, AC-CORE-047

Зависит от волны: T-CORE-004, T-CORE-003, T-AN-002, T-AN-004

### T-AN-005. Tree-sitter экстракторы

Шесть языков отдают символы, прочие файлы идут как unparsed. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0008-tree-sitter-parsers.md](adr/0008-tree-sitter-parsers.md)

AC: AC-ANALYZER-003

Зависит от волны: T-CORE-004, T-CORE-003, T-AN-002, T-AN-004

### T-AN-006. Чекпоинты шагов

Успешный шаг с тем же input_hash не вызывает модель. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-analyzer/pipelines-init.md](specs/daas-analyzer/pipelines-init.md)

AC: AC-ANALYZER-001, AC-ANALYZER-002

Зависит от волны: T-CORE-004, T-CORE-003, T-AN-002, T-AN-004

### T-AN-007. Шаг project_map

Шаг пишет стек и описание, если описание было пустым. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/project-map.md](analyzer/prompts/project-map.md), [contracts/llm/project_map.schema.json](contracts/llm/project_map.schema.json)

AC: AC-ANALYZER-037

Зависит от волны: T-CORE-005, T-CORE-011, T-AN-005, T-AN-006

### T-CORE-007. Чтение разделов

Список, тело и версии раздела. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [contracts/openapi/daas-core.yaml](contracts/openapi/daas-core.yaml)

AC: AC-CORE-013

Зависит от волны: T-CORE-005, T-CORE-011, T-AN-005, T-AN-006

### T-CORE-006. Чтение паспорта

Паспорт собирает manual и auto без значений env. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/catalog.md](specs/daas-core/catalog.md)

AC: AC-CORE-012, AC-CORE-040

Зависит от волны: T-CORE-005, T-CORE-011, T-AN-005, T-AN-006

### T-FE-002. Селектор и форма тенанта

Селектор пишет localStorage, форма создаёт тенант. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-001, AC-FRONTEND-002, AC-FRONTEND-024

Зависит от волны: T-CORE-005, T-CORE-011, T-AN-005, T-AN-006

### T-AN-008. Шаг modules

Чекпоинт modules сохраняет JSON каталогов. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/modules.md](analyzer/prompts/modules.md)

AC: AC-ANALYZER-038

Зависит от волны: T-AN-007, T-CORE-007, T-CORE-006, T-FE-002

### T-AN-009. Шаг api

Операции и контракты пишутся в Postgres. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/api.md](analyzer/prompts/api.md)

AC: AC-ANALYZER-003

Зависит от волны: T-AN-007, T-CORE-007, T-CORE-006, T-FE-002

### T-CORE-008. Сборка графа

Одна линия на пару, бейдж, foreign и ui_state. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/graph.md](specs/daas-core/graph.md), [adr/0030-confidence-ui-mapping.md](adr/0030-confidence-ui-mapping.md)

AC: AC-CORE-014, AC-CORE-015, AC-CORE-049

Зависит от волны: T-AN-007, T-CORE-007, T-CORE-006, T-FE-002

### T-FE-003. Форма добавления сервиса

Форма шлёт ветку, ссылки и группы логов и открывает граф после 202. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-003

Зависит от волны: T-AN-007, T-CORE-007, T-CORE-006, T-FE-002

### T-AN-010. Шаг integrations

Интеграции, отпечатки и key_env без значений. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/integrations.md](analyzer/prompts/integrations.md), [analyzer/skills/no-secrets.md](analyzer/skills/no-secrets.md)

AC: AC-ANALYZER-040, AC-ANALYZER-046, AC-ANALYZER-028, AC-ANALYZER-041, AC-CORE-062

Зависит от волны: T-AN-008, T-AN-009, T-CORE-008, T-FE-003

### T-AN-011. Шаг documentation

Русский текст, живые source_ref, потолок токенов. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/documentation.md](analyzer/prompts/documentation.md)

AC: AC-ANALYZER-004, AC-ANALYZER-005, AC-ANALYZER-006, AC-ANALYZER-029, AC-ANALYZER-035

Зависит от волны: T-AN-008, T-AN-009, T-CORE-008, T-FE-003

### T-FE-004. Холст графа ELK

Ортогональная раскладка один раз, БД внутри сервиса, бейдж на ребре. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0007-react-flow-elkjs.md](adr/0007-react-flow-elkjs.md)

AC: AC-FRONTEND-004, AC-FRONTEND-005, AC-FRONTEND-008, AC-FRONTEND-030

Зависит от волны: T-AN-008, T-AN-009, T-CORE-008, T-FE-003

### T-CORE-018. Резолвер отпечатков

Неизвестная цель становится заглушкой и заменяется после появления сервиса. depends_on соблюдается внутри волны: задача ждёт T-AN-010, хотя обе в волне 8. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/graph.md](specs/daas-core/graph.md), [adr/0041-alias-tenant-scope.md](adr/0041-alias-tenant-scope.md), [specs/demo-services/alias-fixtures.md](specs/demo-services/alias-fixtures.md), [adr/0052-resolve-job-scope.md](adr/0052-resolve-job-scope.md), [adr/0053-test-clock.md](adr/0053-test-clock.md)

AC: AC-CORE-023, AC-CORE-025, AC-CORE-033, AC-CORE-034, AC-CORE-035, AC-CORE-037, AC-CORE-064, AC-CORE-065, AC-CORE-066, AC-CORE-067

Зависит от волны: T-CORE-008, T-AN-010

### T-AN-012. Шаг chunks и запись Qdrant

План границ или детерминированная нарезка, upsert точек. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/chunks.md](analyzer/prompts/chunks.md), [adr/0015-chunk-id-format.md](adr/0015-chunk-id-format.md), [adr/0032-chunk-step-offsets.md](adr/0032-chunk-step-offsets.md)

AC: AC-ANALYZER-013, AC-ANALYZER-032

Зависит от волны: T-AN-010, T-AN-011, T-FE-004, T-CORE-018

### T-AN-013. Потребитель очереди init

Ack после чекпоинта, heartbeat, отмена job уважается. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0028-rabbit-ack-and-reaper.md](adr/0028-rabbit-ack-and-reaper.md)

AC: AC-ANALYZER-017, AC-ANALYZER-018, AC-ANALYZER-048, AC-ANALYZER-050, AC-ANALYZER-051

Зависит от волны: T-AN-010, T-AN-011, T-FE-004, T-CORE-018

### T-FE-006. Панель документации

Таб документации рендерит markdown и не даёт его редактировать. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-010, AC-FRONTEND-011, AC-FRONTEND-021, AC-FRONTEND-029

Зависит от волны: T-AN-010, T-AN-011, T-FE-004, T-CORE-018

### T-FE-008. Проверка Mermaid

Битая диаграмма показывает ошибку и не роняет панель. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-012

Зависит от волны: T-AN-010, T-AN-011, T-FE-004, T-CORE-018

## S2. Обновления и CI runner

| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-CORE-013 | [#41](https://github.com/t1menar/daas-infra/issues/41) | CI-эндпоинты sha и приём обновления | daas-core | 10 | T3 | open | | |
| T-CORE-014 | [#42](https://github.com/t1menar/daas-infra/issues/42) | Батчер окна | daas-core | 10 | T2 | open | | |
| T-CI-001 | [#43](https://github.com/t1menar/daas-infra/issues/43) | Каркас CLI runner | daas-ci-runner | 10 | T4 | open | | |
| T-AN-014 | [#44](https://github.com/t1menar/daas-infra/issues/44) | Triage обновления | daas-analyzer | 10 | T2 | open | | |
| T-CORE-015 | [#45](https://github.com/t1menar/daas-infra/issues/45) | Порог большого diff | daas-core | 11 | T2 | open | | |
| T-AN-015 | [#46](https://github.com/t1menar/daas-infra/issues/46) | Minimal-edit | daas-analyzer | 11 | T2 | open | | |
| T-AN-016 | [#47](https://github.com/t1menar/daas-infra/issues/47) | Частичная переиндексация | daas-analyzer | 11 | T2 | open | | |
| T-CI-002 | [#48](https://github.com/t1menar/daas-infra/issues/48) | Команда отправки diff | daas-ci-runner | 11 | T3 | open | | |
| T-CI-003 | [#49](https://github.com/t1menar/daas-infra/issues/49) | Примеры GitLab CI и GitHub Actions | daas-ci-runner | 12 | T4 | open | | |
| T-INFRA-006 | [#50](https://github.com/t1menar/daas-infra/issues/50) | Эмулятор CI | daas-infra | 12 | T3 | open | | |
| T-CORE-017 | [#51](https://github.com/t1menar/daas-infra/issues/51) | Поток SSE | daas-core | 12 | T2 | open | | |
| T-FE-010 | [#52](https://github.com/t1menar/daas-infra/issues/52) | Клиент SSE на графе | daas-frontend | 12 | T3 | open | | |

### T-CORE-013. CI-эндпоинты sha и приём обновления

last-documented-sha и POST updates отвечают 202 сразу. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/batcher.md](specs/daas-core/batcher.md)

AC: AC-CORE-010, AC-CORE-011

Зависит от волны: T-AN-012, T-AN-013, T-FE-006, T-FE-008

### T-CORE-014. Батчер окна

Окно 30 секунд, максимум 20 коммитов и 120 секунд, одно активное обновление. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0013-idempotency-and-batching.md](adr/0013-idempotency-and-batching.md)

AC: AC-CORE-006, AC-CORE-007, AC-CORE-008, AC-CORE-030, AC-CORE-063

Зависит от волны: T-AN-012, T-AN-013, T-FE-006, T-FE-008

### T-CI-001. Каркас CLI runner

Команда update читает env и пишет JSON-логи без секретов. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-ci-runner/overview.md](specs/daas-ci-runner/overview.md), [specs/daas-ci-runner/config.md](specs/daas-ci-runner/config.md)

AC: AC-CIRUNNER-007, AC-CIRUNNER-008, AC-CIRUNNER-009, AC-CIRUNNER-010, AC-CIRUNNER-011

Зависит от волны: T-AN-012, T-AN-013, T-FE-006, T-FE-008

### T-AN-014. Triage обновления

Класс cosmetic не переписывает разделы и двигает sha. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [analyzer/prompts/triage.md](analyzer/prompts/triage.md)

AC: AC-ANALYZER-009

Зависит от волны: T-AN-012, T-AN-013, T-FE-006, T-FE-008

### T-CORE-015. Порог большого diff

Свыше порога ставится полный реанализ, сверх жёсткого gzip ответ 413. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0021-diff-size-full-reanalysis.md](adr/0021-diff-size-full-reanalysis.md)

AC: AC-CORE-009, AC-CORE-056, AC-CORE-057, AC-CORE-058, AC-CORE-059

Зависит от волны: T-CORE-013, T-CORE-014, T-CI-001, T-AN-014

### T-AN-015. Minimal-edit

Точечная правка в одной транзакции с outbox, сбой оставляет прежний sha. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-analyzer/pipelines-update.md](specs/daas-analyzer/pipelines-update.md)

AC: AC-ANALYZER-010, AC-ANALYZER-011, AC-ANALYZER-022, AC-ANALYZER-049

Зависит от волны: T-CORE-013, T-CORE-014, T-CI-001, T-AN-014

### T-AN-016. Частичная переиндексация

Меняются только чанки с новым content_hash. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-analyzer/indexing.md](specs/daas-analyzer/indexing.md)

AC: AC-ANALYZER-012

Зависит от волны: T-CORE-013, T-CORE-014, T-CI-001, T-AN-014

### T-CI-002. Команда отправки diff

Runner спрашивает sha, шлёт gzip diff и пропускает нецелевую ветку. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-ci-runner/overview.md](specs/daas-ci-runner/overview.md)

AC: AC-CIRUNNER-001, AC-CIRUNNER-002, AC-CIRUNNER-003, AC-CIRUNNER-005, AC-CIRUNNER-006

Зависит от волны: T-CORE-013, T-CORE-014, T-CI-001, T-AN-014

### T-CI-003. Примеры GitLab CI и GitHub Actions

Пример GitLab содержит allow_failure и правило целевой ветки. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-ci-runner/overview.md](specs/daas-ci-runner/overview.md)

AC: AC-CIRUNNER-004

Зависит от волны: T-CORE-015, T-AN-015, T-AN-016, T-CI-002

### T-INFRA-006. Эмулятор CI

POST /emulate/push пересылает тот же контракт в core. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/mocks/ci-emulator.md](specs/mocks/ci-emulator.md), [adr/0029-ci-emulator-in-infra.md](adr/0029-ci-emulator-in-infra.md)

AC: AC-INFRA-011, AC-INFRA-014

Зависит от волны: T-CORE-015, T-AN-015, T-AN-016, T-CI-002

### T-CORE-017. Поток SSE

Кадры id event data, Last-Event-ID и 409 на протухший id. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/sse.md](specs/daas-core/sse.md), [adr/0017-sse-event-stream.md](adr/0017-sse-event-stream.md)

AC: AC-CORE-017, AC-CORE-018, AC-CORE-046

Зависит от волны: T-CORE-015, T-AN-015, T-AN-016, T-CI-002

### T-FE-010. Клиент SSE на графе

job.succeeded перезапрашивает граф без перезагрузки страницы. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-020

Зависит от волны: T-CORE-015, T-AN-015, T-AN-016, T-CI-002

## S3. Поиск и MCP

| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-CORE-016 | [#53](https://github.com/t1menar/daas-infra/issues/53) | Гибридный поиск | daas-core | 13 | T2 | open | | |
| T-AN-017 | [#54](https://github.com/t1menar/daas-infra/issues/54) | Переиндексация через алиас | daas-analyzer | 13 | T2 | open | | |
| T-MCP-001 | [#55](https://github.com/t1menar/daas-infra/issues/55) | Сервер MCP Streamable HTTP | daas-mcp | 13 | T3 | open | | |
| T-MCP-002 | [#56](https://github.com/t1menar/daas-infra/issues/56) | Инструменты search_docs, get_service, get_section | daas-mcp | 13 | T3 | open | | |
| T-MCP-003 | [#57](https://github.com/t1menar/daas-infra/issues/57) | Инструменты API, зависимостей, графа и impact | daas-mcp | 14 | T3 | open | | |
| T-FE-012 | [#58](https://github.com/t1menar/daas-infra/issues/58) | Экран поиска | daas-frontend | 14 | T3 | open | | |
| T-FE-009 | [#59](https://github.com/t1menar/daas-infra/issues/59) | Список интеграций ребра | daas-frontend | 14 | T3 | open | | |

### T-CORE-016. Гибридный поиск

Точные поля Postgres впереди RRF dense и sparse. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [data/qdrant.md](data/qdrant.md), [adr/0011-hybrid-search-rrf.md](adr/0011-hybrid-search-rrf.md)

AC: AC-CORE-016, AC-CORE-038, AC-CORE-050, AC-CORE-039

Зависит от волны: T-CI-003, T-INFRA-006, T-CORE-017, T-FE-010

### T-AN-017. Переиндексация через алиас

Новая коллекция, сверка count, запрет смешивать источники векторов. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0012-collection-aliases.md](adr/0012-collection-aliases.md), [adr/0026-bridge-embeddings.md](adr/0026-bridge-embeddings.md)

AC: AC-ANALYZER-014, AC-ANALYZER-015

Зависит от волны: T-CI-003, T-INFRA-006, T-CORE-017, T-FE-010

### T-MCP-001. Сервер MCP Streamable HTTP

Семь инструментов, только чтение и POST search. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-mcp/overview.md](specs/daas-mcp/overview.md), [adr/0009-mcp-streamable-http.md](adr/0009-mcp-streamable-http.md)

AC: AC-MCP-001, AC-MCP-009

Зависит от волны: T-CI-003, T-INFRA-006, T-CORE-017, T-FE-010

### T-MCP-002. Инструменты search_docs, get_service, get_section

Ответы совпадают с GET и POST core. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [contracts/mcp-tools.md](contracts/mcp-tools.md)

AC: AC-MCP-002, AC-MCP-003, AC-MCP-004, AC-MCP-010

Зависит от волны: T-CI-003, T-INFRA-006, T-CORE-017, T-FE-010

### T-MCP-003. Инструменты API, зависимостей, графа и impact

impact_analysis обходит граф не глубже заданного depth. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [contracts/mcp-tools.md](contracts/mcp-tools.md), [adr/0034-impact-analysis-bfs.md](adr/0034-impact-analysis-bfs.md)

AC: AC-MCP-005, AC-MCP-006, AC-MCP-007, AC-MCP-008

Зависит от волны: T-CORE-016, T-AN-017, T-MCP-001, T-MCP-002

### T-FE-012. Экран поиска

Поиск выбранного тенанта показывает exact выше hybrid. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-023

Зависит от волны: T-CORE-016, T-AN-017, T-MCP-001, T-MCP-002

### T-FE-009. Список интеграций ребра

Клик по линии открывает тип, направление, метод и уверенность. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-009

Зависит от волны: T-CORE-016, T-AN-017, T-MCP-001, T-MCP-002

## S4. Админка, резолвер, диагност

| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-FE-005 | [#36](https://github.com/t1menar/daas-infra/issues/36) | Стили узлов и рёбер | daas-frontend | 14 | T3 | open | | |
| T-CORE-019 | [#61](https://github.com/t1menar/daas-infra/issues/61) | Удаление сервиса в заглушку | daas-core | 15 | T2 | open | | |
| T-CORE-020 | [#62](https://github.com/t1menar/daas-infra/issues/62) | Операции job в админке | daas-core | 15 | T3 | done | https://github.com/t1menar/daas-core/pull/13 | a716a9b214149cd1f4b223fe476920e3321c4eb0 |
| T-CORE-021 | [#63](https://github.com/t1menar/daas-infra/issues/63) | DLQ | daas-core | 15 | T3 | open | | |
| T-CORE-022 | [#64](https://github.com/t1menar/daas-infra/issues/64) | Правка ручного паспорта и связка заглушки | daas-core | 15 | T3 | open | | |
| T-AN-021 | [#65](https://github.com/t1menar/daas-infra/issues/65) | Расчёт устаревания | daas-analyzer | 16 | T3 | open | | |
| T-CORE-024 | [#66](https://github.com/t1menar/daas-infra/issues/66) | Reaper зависших job | daas-core | 16 | T2 | open | | |
| T-AN-019 | [#67](https://github.com/t1menar/daas-infra/issues/67) | Агент-диагност | daas-analyzer | 16 | T2 | open | | |
| T-FE-011 | [#68](https://github.com/t1menar/daas-infra/issues/68) | Экраны админки | daas-frontend | 16 | T3 | open | | |

### T-FE-005. Стили узлов и рёбер

Заглушка, пунктир предполагаемой связи, чужой тенант, приглушённое устаревание. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-006, AC-FRONTEND-007, AC-FRONTEND-013, AC-FRONTEND-014, AC-FRONTEND-022, AC-FRONTEND-031, AC-FRONTEND-033

Зависит от волны: T-AN-008, T-AN-009, T-CORE-008, T-FE-003

### T-CORE-019. Удаление сервиса в заглушку

DELETE сервиса оставляет зависимым stub. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0023-admin-mutations.md](adr/0023-admin-mutations.md)

AC: AC-CORE-024

Зависит от волны: T-MCP-003, T-FE-012, T-FE-009, T-FE-005

### T-CORE-020. Операции job в админке

Retry, reanalyze, diagnose и cancel по допустимым статусам. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/ops.md](specs/daas-core/ops.md)

AC: AC-CORE-019, AC-CORE-020, AC-CORE-021, AC-CORE-032

Зависит от волны: T-MCP-003, T-FE-012, T-FE-009, T-FE-005

### T-CORE-021. DLQ

Приём q.dlq, retry публикует снова, discard только меняет статус. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-core/ops.md](specs/daas-core/ops.md)

AC: AC-CORE-022

Зависит от волны: T-MCP-003, T-FE-012, T-FE-009, T-FE-005

### T-CORE-022. Правка ручного паспорта и связка заглушки

PATCH заменяет manual-массивы и не трогает auto. Link переназначает цель. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0022-manual-passport-fields.md](adr/0022-manual-passport-fields.md)

AC: AC-CORE-029

Зависит от волны: T-MCP-003, T-FE-012, T-FE-009, T-FE-005

### T-AN-021. Расчёт устаревания

archived или коммит старше порога дней ставит staleness=stale. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0020-archived-and-last-commit.md](adr/0020-archived-and-last-commit.md)

AC: AC-ANALYZER-044

Зависит от волны: T-CORE-019, T-CORE-020, T-CORE-021, T-CORE-022

### T-CORE-024. Reaper зависших job

Heartbeat старше 90 секунд возвращает job в очередь или закрывает пятую попытку. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [adr/0028-rabbit-ack-and-reaper.md](adr/0028-rabbit-ack-and-reaper.md)

AC: AC-CORE-026, AC-CORE-048, AC-CORE-055

Зависит от волны: T-CORE-019, T-CORE-020, T-CORE-021, T-CORE-022

### T-AN-019. Агент-диагност

До 8 раундов инструментов, отчёт в diagnose_report, разделы не переписываются. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-analyzer/diagnose.md](specs/daas-analyzer/diagnose.md), [analyzer/prompts/diagnose.md](analyzer/prompts/diagnose.md)

AC: AC-ANALYZER-019

Зависит от волны: T-CORE-019, T-CORE-020, T-CORE-021, T-CORE-022

### T-FE-011. Экраны админки

Jobs, DLQ, заглушки, правка паспорта и тенанта без редактора markdown. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/admin.md](specs/daas-frontend/admin.md)

AC: AC-FRONTEND-016, AC-FRONTEND-017, AC-FRONTEND-018, AC-FRONTEND-019, AC-FRONTEND-025, AC-FRONTEND-026, AC-FRONTEND-027, AC-FRONTEND-028

Зависит от волны: T-CORE-019, T-CORE-020, T-CORE-021, T-CORE-022

## S5. Демо, мост и сквозные сценарии

| ID | Issue | Задача | Репо | Волна | Модель | Статус | PR | sha |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-INFRA-007 | [#69](https://github.com/t1menar/daas-infra/issues/69) | Демо-сервис A checkout | daas-infra | 17 | T3 | open | | |
| T-INFRA-008 | [#70](https://github.com/t1menar/daas-infra/issues/70) | Демо-сервис B inventory | daas-infra | 17 | T3 | open | | |
| T-INFRA-009 | [#71](https://github.com/t1menar/daas-infra/issues/71) | Демо-сервис C billing | daas-infra | 17 | T3 | open | | |
| T-INFRA-004 | [#72](https://github.com/t1menar/daas-infra/issues/72) | llm-bridge очередь и ожидание | daas-infra | 17 | T2 | open | | |
| T-INFRA-005 | [#73](https://github.com/t1menar/daas-infra/issues/73) | Ответ моста файлом и HTTP | daas-infra | 18 | T2 | open | | |
| T-E2E-001 | [#74](https://github.com/t1menar/daas-infra/issues/74) | Сквозной сценарий A B C | daas-infra | 18 | T3 | open | | |
| T-E2E-002 | [#75](https://github.com/t1menar/daas-infra/issues/75) | Online Boutique | daas-infra | 18 | T3 | open | | |
| T-E2E-003 | [#76](https://github.com/t1menar/daas-infra/issues/76) | Обновление, поиск и MCP | daas-infra | 18 | T3 | open | | |
| T-E2E-004 | [#77](https://github.com/t1menar/daas-infra/issues/77) | Дымовая нагрузка приёма обновлений | daas-infra | 19 | T3 | open | | |
| T-FE-007 | [#78](https://github.com/t1menar/daas-infra/issues/78) | Таб истории по sha | daas-frontend | 19 | T3 | open | | |

### T-INFRA-007. Демо-сервис A checkout

HTTP, gRPC-клиент billing и Postgres checkout. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/demo-services/service-a.md](specs/demo-services/service-a.md)

AC: AC-INFRA-014

Зависит от волны: T-AN-021, T-CORE-024, T-AN-019, T-FE-011

### T-INFRA-008. Демо-сервис B inventory

HTTP резерва, топик stock.reserved и Postgres. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/demo-services/service-b.md](specs/demo-services/service-b.md)

AC: AC-INFRA-014

Зависит от волны: T-AN-021, T-CORE-024, T-AN-019, T-FE-011

### T-INFRA-009. Демо-сервис C billing

gRPC Charge, потребитель топика и клиент незаведённого fraud-detector. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/demo-services/service-c.md](specs/demo-services/service-c.md)

AC: AC-INFRA-014

Зависит от волны: T-AN-021, T-CORE-024, T-AN-019, T-FE-011

### T-INFRA-004. llm-bridge очередь и ожидание

Chat completions кладёт inbox и ждёт до дедлайна, embeddings считает сам. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/llm-bridge/overview.md](specs/llm-bridge/overview.md), [adr/0025-llm-bridge.md](adr/0025-llm-bridge.md)

AC: AC-INFRA-007, AC-INFRA-010, AC-INFRA-014

Зависит от волны: T-AN-021, T-CORE-024, T-AN-019, T-FE-011

### T-INFRA-005. Ответ моста файлом и HTTP

Первый валидный ответ побеждает, плохая схема остаётся в inbox. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/llm-bridge/protocol.md](specs/llm-bridge/protocol.md), [specs/llm-bridge/bot-guide.md](specs/llm-bridge/bot-guide.md)

AC: AC-INFRA-008, AC-INFRA-009

Зависит от волны: T-INFRA-007, T-INFRA-008, T-INFRA-009, T-INFRA-004

### T-E2E-001. Сквозной сценарий A B C

Граф демо, чужой тенант, заглушка и её замена. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [acceptance/e2e.md](acceptance/e2e.md), [specs/demo-services/overview.md](specs/demo-services/overview.md)

AC: AC-E2E-001, AC-E2E-002, AC-E2E-003, AC-E2E-004, AC-E2E-010, AC-E2E-011, AC-E2E-012, AC-E2E-013, AC-INFRA-012

Зависит от волны: T-INFRA-007, T-INFRA-008, T-INFRA-009, T-INFRA-004

### T-E2E-002. Online Boutique

Десять сервисов на закреплённом коммите и ожидаемые gRPC-рёбра. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/demo-services/online-boutique.md](specs/demo-services/online-boutique.md)

AC: AC-E2E-006, AC-E2E-014

Зависит от волны: T-INFRA-007, T-INFRA-008, T-INFRA-009, T-INFRA-004

### T-E2E-003. Обновление, поиск и MCP

Новый sha меняет раздел, поиск находит checkout, impact видит соседей. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [acceptance/e2e.md](acceptance/e2e.md)

AC: AC-E2E-005, AC-E2E-007, AC-E2E-008

Зависит от волны: T-INFRA-007, T-INFRA-008, T-INFRA-009, T-INFRA-004

### T-E2E-004. Дымовая нагрузка приёма обновлений

Десять сервисов svc-01..svc-10 принимают по 10 коммитов, в DLQ этих job пусто. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [acceptance/e2e.md](acceptance/e2e.md)

AC: AC-E2E-009

Зависит от волны: T-INFRA-005, T-E2E-001, T-E2E-002, T-E2E-003

### T-FE-007. Таб истории по sha

Версии раздела группируются по sha, новая группа сверху. Объём задачи не урезать. model_tier это класс работы: фактическую модель берёт оркестратор по разделу 14 engineering-standards.

Спека: [specs/daas-frontend/screens.md](specs/daas-frontend/screens.md)

AC: AC-FRONTEND-015

Зависит от волны: T-INFRA-005, T-E2E-001, T-E2E-002, T-E2E-003
