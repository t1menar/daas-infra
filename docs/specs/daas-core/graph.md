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

Воркер `internal/resolver` потребляет `job.resolve`, prefetch 4. Решение по алиасам: [../../adr/0041-alias-tenant-scope.md](../../adr/0041-alias-tenant-scope.md). Фикстура: [../demo-services/alias-fixtures.md](../demo-services/alias-fixtures.md).

Ранг уверенности: `low` = 1, `medium` = 2, `high` = 3.

Для каждой активной интеграции источник - её `source_service_id`. Если `target_alias` не пустой, цель ищется по алиасу и имени, отпечаток эту ветку не перебивает.

Поиск ключа `token` = `target_alias` среди живых сервисов, кроме источника:

1. Свой тенант. Совпадение - `service_alias.alias = token` или `service.name = token` в `tenant_id` источника. Из-за уникальности в тенанте здесь 0 или 1 сервис.
2. Если в своём тенанте совпадение есть, поиск останавливается. Тот же `token` в других тенантах не рассматривается. Ребро обычное, на найденный сервис.
3. Если в своём тенанте пусто, тот же предикат по всем тенантам.
4. Ровно одно совпадение во всех тенантах: обычное межтенантное ребро, `target_service_id` равен этому сервису. Уверенность по [../../adr/0030-confidence-ui-mapping.md](../../adr/0030-confidence-ui-mapping.md), потолка нет.
5. Два и больше совпадений: один stub, `ambiguous=true`, `stub_key` = `alias:{token}`, подпись `неоднозначно`, `target_service_id` пустой. В `graph_node_candidate` ровно эти сервисы, порядок отдачи в API по `service_id` по возрастанию. Случайный выбор запрещён. Уверенность интеграции не выше ранга 2: `high` понижается до `medium`, `medium` и `low` не повышаются.
6. Ноль совпадений по алиасу: дальше обычный поиск по отпечатку, шаги ниже.

Пример своего тенанта. У `shop/checkout` и `payments/billing` алиас `pay-api`. Вызывающий `shop/inventory` с `target_alias=pay-api` связывается с checkout. Billing не кандидат.

Пример чужого тенанта. В `shop` алиаса `fraud-api` нет, он есть только у `payments/billing`. Вызывающий в `shop` получает ребро на billing.

Пример неоднозначности. В `shop` алиаса `ledger` нет, он есть у `payments/billing` и `audit/reporter`. Stub `alias:ledger`, `ambiguous=true`, кандидаты оба сервиса, `confidence=medium`.

Интеграция `kind=db` резолвером не меняется: analyzer уже поставил `target_node_id` на узел database.

Интеграция `kind=broker` ищет цель не по своему отпечатку. `direction=out` это producer, `direction=in` это consumer. Ребро создаёт producer: от него к каждому живому сервису с активной интеграцией того же `fingerprint`, того же `broker_protocol`, `kind=broker` и `direction=in`. Ноль таких сервисов даёт stub `topic:{fingerprint}` с подписью `не инициализирован`. Два и больше consumer дают по ребру на каждого. У топика это fan-out, а не stub `ambiguous`. Несколько producer того же топика тоже не дают stub `ambiguous`: у каждого своя исходящая интеграция и свои рёбра. Случайный выбор здесь не нужен. Правило неоднозначности [ADR-0042](../../adr/0042-fingerprint-ambiguity.md) остаётся для алиаса и для отпечатков `http`, `grpc` и `db`. Свой сервис из кандидатов исключается. Отпечаток топика в списке `fingerprints` сервиса направление не задаёт.

Если `target_alias` пустой и kind не `db` и не `broker`, работает только отпечаток:

1. Найти сервис с тем же fingerprint `kind+value`, не удалённый, не равный источнику.
2. Если кандидатов один, выставить `target_service_id` и узел сервиса. Stub с этим `stub_key` удалить, если на него больше никто не ссылается. Outbox SSE `resolver.stub.replaced`.
3. Если кандидатов нет, создать или найти stub. `stub_key` равен `{fingerprint.kind}:{fingerprint.value}`. Подпись узла: `не инициализирован`. `ambiguous=false`. `target_service_id` пустой.
4. Уверенность пересчитать по ADR-0030. Резолвер не повышает `low` до `high` только из-за появления соседа: `high` остаётся правилам контракта и точного хоста. Совпадение отпечатка без контракта даёт `medium`.
5. Если отпечаток `kind+value` найден у нескольких живых сервисов, действует то же правило, что для алиаса, [ADR-0042](../../adr/0042-fingerprint-ambiguity.md). Сначала сервисы тенанта источника. Один в своём тенанте - ребро на него, чужие не смотрят. Ноль в своём и ровно один во всех - межтенантное ребро. Два и больше оставшихся - stub `ambiguous=true`, `stub_key` = `fingerprint:{kind}:{value}`, подпись `неоднозначно`, кандидаты в `graph_node_candidate`, случайный выбор запрещён, уверенность не выше ранга 2.

Ручная связка `POST /ops/stubs/{id}/link` делает то же, что шаг 2, но цель задана телом, даже если отпечаток не совпал. После связки `confidence` остаётся прежним, `peer_confirmed` не включается. Это ручная привязка узла, не подтверждение контракта.

Удаление сервиса запускает резолвер у источников и создаёт stub заново. Если resolve этого источника уже активен, новая строка job не создаётся: активной ставится `rerun_requested=true`.

## Область ResolveJob

`service_id` в `ResolveJob` это сервис X, который только что успешно инициализирован или чьи интеграции изменились. Один job делает два шага и идемпотентен: повтор не создаёт второе ребро той же пары, того же kind и того же топика. Порядок появления сервисов на итог не влияет. Правило: [ADR-0052](../../adr/0052-resolve-job-scope.md).

1. Разрешить исходящие интеграции X по правилам выше.
2. Во всех тенантах найти заглушки других сервисов, чей ключ совпадает с отпечатком или алиасом X, и пересчитать их теми же правилами. Сначала сервисы тенанта источника заглушки. Одно совпадение даёт ребро, несколько дают stub `ambiguous=true`.

Для брокера интеграция X с `role=consumer` на топике T и протоколе P даёт X сопоставимый ключ `topic:T` вместе с `broker_protocol=P`. Заглушка producer на `topic:T` того же протокола становится ребром producer к X ([ADR-0049](../../adr/0049-broker-edge-direction.md)). Несколько consumer этого топика и протокола получают по ребру каждый: это fan-out, не ambiguous. Ноль consumer оставляет заглушку.

Симметрия та же. Если consumer появился раньше producer, шаг 1 job producer находит уже существующих consumer и ставит те же рёбра. Если producer появился раньше, шаг 2 job consumer снимает заглушку `topic:T`. Второй consumer того же топика добавляет своё ребро, даже когда заглушку уже снял первый: пересчёт смотрит всех текущих consumer, а не только оставшуюся заглушку.

Если у сервиса-источника исходящей интеграции уже есть активный resolve, новая строка job не создаётся: активной ставится `rerun_requested=true`, как в [ADR-0040](../../adr/0040-job-and-outbox-columns.md). Успешная замена stub публикует SSE `resolver.stub.replaced`.

## Поиск

`internal/search` выполняет алгоритм из [../../data/qdrant.md](../../data/qdrant.md). Пустой query - `VALIDATION_ERROR`.

`GET /services/{id}/impact` и MCP используют один метод `Impact(serviceID, depth)`. Глубина по умолчанию `DAAS_IMPACT_DEPTH`. Обход BFS в обе стороны, лимит 200 узлов, `truncated` если упёрлись. [../../adr/0034-impact-analysis-bfs.md](../../adr/0034-impact-analysis-bfs.md).

AC: AC-CORE-014, AC-CORE-015, AC-CORE-016, AC-CORE-023, AC-CORE-024, AC-CORE-025, AC-CORE-033, AC-CORE-034, AC-CORE-035, AC-CORE-037, AC-CORE-064, AC-CORE-065, AC-CORE-066, AC-CORE-067.
