# Граф, резолвер и поиск

## Сборка ребра

`GET /api/v1/graph` не читает координаты. Узлы - все `graph_node` живых сервисов плюс stub, database и broker.

`foreign=true`, если query `tenant_id` задан и `node.tenant_id` другой. Без query все `foreign=false`.

Ребро строится так:

1. Взять активные интеграции.
2. Ключ пары - меньший uuid узла источника и uuid узла цели, чтобы A-B и B-A стали одной линией. Для интеграции источник - узел сервиса `source_service_id`. Цель - `target_node_id`, а если он пуст, узел сервиса `target_service_id`.
3. `bidirectional=true`, если внутри пары есть интеграции в обе стороны.
4. `badge` считает интеграции по `kind`.
5. `ui_state=confirmed`, только если каждая интеграция пары `high`. Иначе `assumed`.
6. `id` ребра - строка `{min}:{max}`, не uuid.

`GET .../pairs/{sourceServiceId}/{targetNodeId}/integrations` возвращает интеграции этой пары и тот же `ui_state`.

Узел БД имеет `parent_id` узла сервиса-владельца. Фронтенд делает из этого compound, [../../adr/0007-react-flow-elkjs.md](../../adr/0007-react-flow-elkjs.md).

## Резолвер

Воркер `internal/resolver` потребляет `job.resolve`, prefetch 4.

Для каждой активной интеграции сервиса и интеграций, где отпечаток совпал:

1. Найти сервис с тем же fingerprint `kind+value`, не удалённый, не равный источнику.
2. Если кандидатов один, выставить `target_service_id` и узел сервиса. Stub с этим `stub_key` удалить, если на него больше никто не ссылается. Outbox SSE `resolver.stub.replaced`.
3. Если кандидатов нет, создать или найти stub. `stub_key` равен `{fingerprint.kind}:{fingerprint.value}`. Подпись узла: `не инициализирован`. `target_service_id` пустой.
4. Уверенность пересчитать по [../../adr/0030-confidence-ui-mapping.md](../../adr/0030-confidence-ui-mapping.md). Резолвер не повышает `low` до `high` только из-за появления соседа: `high` остаётся правилам контракта и точного хоста. Совпадение отпечатка без контракта даёт `medium`.

Ручная связка `POST /ops/stubs/{id}/link` делает то же, что шаг 2, но цель задана телом, даже если отпечаток не совпал. После связки `confidence` остаётся прежним, `peer_confirmed` не включается. Это ручная привязка узла, не подтверждение контракта.

Удаление сервиса запускает резолвер у источников и создаёт stub заново. Если resolve этого источника уже активен, новая строка job не создаётся: активной ставится `rerun_requested=true`.

## Поиск

`internal/search` выполняет алгоритм из [../../data/qdrant.md](../../data/qdrant.md). Пустой query - `VALIDATION_ERROR`.

`GET /services/{id}/impact` и MCP используют один метод `Impact(serviceID, depth)`. Глубина по умолчанию `DAAS_IMPACT_DEPTH`. Обход BFS в обе стороны, лимит 200 узлов, `truncated` если упёрлись. [../../adr/0034-impact-analysis-bfs.md](../../adr/0034-impact-analysis-bfs.md).

AC: AC-CORE-014, AC-CORE-015, AC-CORE-016, AC-CORE-023, AC-CORE-024, AC-CORE-025.
