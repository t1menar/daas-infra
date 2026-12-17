# Системная спецификация DaaS

Documentation as a Service генерирует русскую документацию по git-репозиторию, обновляет её по коммитам в целевую ветку, строит граф интеграций, ищет по ней и отдаёт её модели через MCP.

Авторизации нет. Тенант делит данные. Граф виден целиком, чужой тенант подсвечивается.

## Контекст

```mermaid
C4Context
title Контекст DaaS
Person(user, "Пользователь", "Создает тенант и сервис, смотрит граф")
System(daas, "DaaS", "Документация, граф, поиск, MCP")
System_Ext(git, "Git-хостинг", "GitHub или GitLab")
System_Ext(llm, "LLM API", "OpenAI-compatible")
System_Ext(bot, "Внешняя модель", "Читает MCP и может отвечать через мост")
Rel(user, daas, "Формы и граф")
Rel(daas, git, "Читает репозиторий")
Rel(daas, llm, "Генерирует текст")
Rel(bot, daas, "Инструменты MCP")
```

## Контейнеры

```mermaid
C4Container
title Контейнеры DaaS
Person(user, "Пользователь")
Container_Boundary(edge, "Nginx") {
  Container(ui, "daas-frontend", "React", "Граф и админка")
  Container(core, "daas-core", "Go", "API, outbox, резолвер")
  Container(mcp, "daas-mcp", "Python", "Read-only MCP")
}
Container(an, "daas-analyzer", "Python", "Init, update, индекс")
ContainerDb(pg, "PostgreSQL", "16", "Источник истины")
ContainerDb(qd, "Qdrant", "1.12", "Индекс чанков")
ContainerQueue(mq, "RabbitMQ", "4", "Jobs и DLQ")
Container(mock, "llm-mock", "Python", "Профиль test")
Container(bridge, "llm-bridge", "Python", "Профиль test")
Rel(user, ui, "HTTPS")
Rel(ui, core, "/api")
Rel(mcp, core, "GET и search")
Rel(core, pg, "SQL")
Rel(core, mq, "Публикует outbox")
Rel(an, mq, "Потребляет jobs")
Rel(an, pg, "Пишет документы")
Rel(an, qd, "Пишет точки")
Rel(core, qd, "Читает поиск")
Rel(an, mock, "provider=mock")
Rel(an, bridge, "provider=bridge")
```

## Компоненты core

```mermaid
C4Component
title Компоненты daas-core
Container_Boundary(core, "daas-core") {
  Component(cat, "catalog", "Go", "Тенанты и сервисы")
  Component(docs, "docs", "Go", "Чтение разделов")
  Component(graph, "graph", "Go", "Сборка ребер")
  Component(res, "resolver", "Go", "Отпечатки и заглушки")
  Component(search, "search", "Go", "Exact и RRF")
  Component(ci, "ci", "Go", "Прием обновлений и батчер")
  Component(ops, "ops", "Go", "Jobs, DLQ, админ-правки")
  Component(box, "outbox", "Go", "Диспетчер")
  Component(sse, "sse", "Go", "Поток событий")
}
```

Пакеты и правила: [daas-core/overview.md](daas-core/overview.md).

## Компоненты analyzer

```mermaid
C4Component
title Компоненты daas-analyzer
Container_Boundary(an, "daas-analyzer") {
  Component(pipe, "pipelines", "Python", "Init, update, diagnose")
  Component(llm, "llm", "Python", "real, mock, bridge")
  Component(parse, "parsers", "Python", "tree-sitter и контракты")
  Component(idx, "indexing", "Python", "Чанки и Qdrant")
  Component(gitc, "git", "Python", "Clone, ветка, archived")
}
```

Пайплайны: [daas-analyzer/pipelines-init.md](daas-analyzer/pipelines-init.md), [daas-analyzer/pipelines-update.md](daas-analyzer/pipelines-update.md).

## Домены

| Домен | Где живёт | Ответственность |
| --- | --- | --- |
| identity | core | одна организация и тенанты, без пользователей |
| catalog | core | сервис, паспорт, ручные поля |
| docs | analyzer пишет, core читает | разделы, версии, source_refs |
| graph | analyzer пишет факты, core собирает рёбра и резолвит | интеграции, узлы, заглушки |
| resolver | core | матчинг отпечатков |
| ops | core | jobs, ретраи, DLQ, админка |
| search | core | exact Postgres и RRF Qdrant |
| index | analyzer | эмбеддинги и точки |

## Потоки

### Создать тенант

1. UI `POST /api/v1/tenants` с именем и необязательным deploy-токеном.
2. Core шифрует токен по [ADR-0014](../adr/0014-deploy-token-encryption.md) и возвращает тенант без секрета.
3. Шапка запоминает выбранный `tenant_id` в `localStorage` ключе `daas.tenantId`.

### Добавить сервис

1. Форма шлёт `POST /api/v1/tenants/{id}/services`. Пустая ветка значит default branch, [ADR-0019](../adr/0019-target-branch.md).
2. Core создаёт сервис, job `init` в `queued`, строку outbox `job.init`.
3. Ответ 202 с `service_id` и `job_id`.
4. UI открывает граф и слушает SSE.

### Инициализация

Шесть шагов с чекпоинтом: `project_map`, `modules`, `api`, `integrations`, `documentation`, `chunks`. Промпты: [../analyzer/prompts/](../analyzer/prompts/). Схемы: [../contracts/llm/](../contracts/llm/). После успеха `last_documented_sha` равен HEAD клона, резолвер получает `job.resolve`.

### Обновление по коммиту

1. CI или эмулятор читает last documented sha и шлёт `POST .../updates`.
2. Core отвечает 202. Батчер склеивает sha в окне 30 с, не больше 20 коммитов, не дольше 120 с, [ADR-0013](../adr/0013-idempotency-and-batching.md).
3. Analyzer делает triage или полный реанализ, если diff больше порога, [ADR-0021](../adr/0021-diff-size-full-reanalysis.md).
4. Успех пишется одной транзакцией Postgres и outbox. Индексатор обновляет только изменённые чанки.
5. Сбой оставляет прежний sha и кладёт сообщение в DLQ. UI показывает «актуальна на sha X».

### Просмотр графа

`GET /api/v1/graph`. Одна линия на пару узлов, бейдж количества по типам, `ui_state` confirmed или assumed, [ADR-0030](../adr/0030-confidence-ui-mapping.md). Клик по линии грузит список интеграций.

### Поиск

`POST /api/v1/search`. Сначала точные поля паспорта, затем RRF, [../data/qdrant.md](../data/qdrant.md).

### MCP

Внешняя модель вызывает инструменты [../contracts/mcp-tools.md](../contracts/mcp-tools.md). MCP ходит в core только на чтение и search.

## НФТ

| Требование | Как принимается |
| --- | --- |
| 2000 сервисов в каталоге | k6 50 VU 5 минут, p95 списка, паспорта и поиска меньше 500 мс, p95 графа меньше 2000 мс, ошибок меньше 1 процента; AC-CORE-039, пороги [ADR-0043](../adr/0043-measurable-nfr.md) |
| 100 обновлений в минуту | 100 POST за 60 с, p95 меньше 200 мс, каждый ответ 202; AC-CORE-011 и AC-E2E-009 |
| Граф 500 узлов без лагов | фикстура 500 узлов и 700 рёбер, раскладка ELK меньше 3000 мс, первая отрисовка меньше 5 с, long task короче 50 мс; AC-FRONTEND-004 |
| MacBook M1 Pro 16 ГБ arm64 | образы `linux/arm64`, пределы памяти из [compose.md](daas-infra/compose.md), одновременно не больше 2 вызовов LLM |

Пагинация списка сервисов: query `limit` по умолчанию 100, максимум 100, `cursor` - opaque uuid последнего id. Это добавление к каталогу, не отдельный домен.

## Куда дальше

| Тема | Файл |
| --- | --- |
| DDL | [../data/postgres-ddl.sql](../data/postgres-ddl.sql) |
| Qdrant | [../data/qdrant.md](../data/qdrant.md) |
| OpenAPI | [../contracts/openapi/daas-core.yaml](../contracts/openapi/daas-core.yaml) |
| Очереди | [../contracts/asyncapi/daas-rabbitmq.yaml](../contracts/asyncapi/daas-rabbitmq.yaml) |
| Решения | [../decisions-log.md](../decisions-log.md) |
| Этапы | [../delivery-plan.md](../delivery-plan.md) |
| Задачи | [../backlog.md](../backlog.md) |
