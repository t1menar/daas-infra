# Тест-план DaaS, тег spec-v1.1

План приёмки продукта Documentation as a Service по зафиксированной спеке. На этом шаге есть только план, матрица трассировки и проверка полноты. Код тестов не пишется.

Машиночитаемая матрица: [traceability.yaml](traceability.yaml). Та же матрица для чтения: [traceability.md](traceability.md).

## 1. Цель и область

Цель: каждый критерий приёмки тега `spec-v1.1` имеет один основной тест, известные данные, режим LLM и место в будущем каталоге `tests/`. Релиз возможен, когда все эти тесты зелёные и нет открытых дефектов severity `critical` и `major`.

В области:

- сервисы daas-core, daas-analyzer, daas-frontend, daas-ci-runner, daas-mcp, daas-infra (compose, моки, демо, эмулятор CI, llm-bridge);
- сквозные сценарии AC-E2E;
- контракт HTTP и очередей;
- качество сгенерированной документации;
- нагрузочные пороги из [ADR-0043](../adr/0043-measurable-nfr.md).

Вне области этого документа:

- код тестов, образы и workflow, которых ещё нет в соседних репозиториях;
- смена AC, контрактов и ADR. Расхождения записаны вопросами к аналитику, спека не правится;
- авторизация продукта: её нет, тенант - граница данных, не прав ([engineering-standards.md](../engineering-standards.md), раздел 3).

Unit-тесты сервиса остаются в его репозитории и закрывают порог покрытия из раздела 9 инженерных стандартов. Строку матрицы они не заменяют. Канонический приёмочный тест - файл из колонки «Файл».

## 2. Источник критериев

| Поле | Значение |
| --- | --- |
| Тег | `spec-v1.1`, ещё не поставлен |
| Коммит тега | записывается в матрицу, когда тег поставлен |
| Объект тега | появится вместе с тегом |
| Критерии | `docs/acceptance/*.md` рабочего дерева, пока тега нет |
| Число AC | 208 |

Состав: CORE 67, ANALYZER 50, FRONTEND 34, CIRUNNER 12, MCP 11, INFRA 20, E2E 14. Строки «изъят» в число не входят.

Тег `spec-v1.0` остаётся на коммите `95d3278ab1b2dfa1509241699e6b233b986696ac`. Тег `spec-v1.1` ещё не поставлен. Пока локального тега нет, `scripts/check_traceability.py` сверяет `docs/acceptance` с рабочим деревом и печатает предупреждение. Если тег есть, а `spec_commit` в матрице нет, команда предупреждает и всё равно сверяет приёмку с тегом. Заданный `spec_commit`, который не совпал с тегом, и расхождение приёмки с тегом - ошибки. Полный список предупреждений и ошибок: [ci.md](../ci.md). Номера задач в матрице взяты из `backlog.yaml` (issues #3-#78). AC-CIRUNNER-012 в бэклоге появится правкой Разработчика: до этого расхождение с `backlog.yaml` - предупреждение, не ошибка.

Нумерация AC не сплошная. Пропуски помечены строками без заголовка `###` и не переиспользуются: AC-ANALYZER-039, AC-ANALYZER-045, AC-FRONTEND-032, AC-INFRA-015, AC-INFRA-017. В матрице только критерии с заголовком. Выдуманных критериев нет.

Порядок в `docs/acceptance/core.md`: AC-CORE-065 записан выше AC-CORE-064. В матрице строки идут по номеру.

## 3. Уровни и инструменты

Идентификатор уровня пишется в матрице латиницей.

| Уровень | Что доказывает | Инструмент | Стенд в матрице |
| --- | --- | --- | --- |
| `contract` | Состав CI, лимиты compose, DDL, фикстуры, примеры pipeline, схема ответа мока | чтение файлов, JSON Schema, уже существующие `redocly` и `asyncapi validate` | `static` или `process` |
| `integration` | Поведение одного сервиса на реальном Postgres, RabbitMQ или Qdrant либо на одном мок-процессе | pytest, testcontainers либо процесс мока | `testcontainers`, `process`, `compose` |
| `e2e-api` | Сценарий через Nginx на живом compose | pytest | `compose` |
| `e2e-ui` | То же глазами браузера | Playwright | `compose` |
| `load` | Пороги ADR-0043 | k6 на хосте; сценарий с реальными git-коммитами - pytest, потому что k6 не делает коммиты | `k6` или `compose` |
| `docs-quality` | Текст, паспорт и интеграции уже построенной документации | pytest поверх стенда | `compose` |

Стенд `compose` всегда с именем проекта `daas`: `docker compose -p daas`. Имя в спеке не задано, это правило прогона, чтобы тома и сеть не смешивались с ручным стендом.

Контрактный прогон живого core (schemathesis или другой раннер, который сверяет ответ со схемой операции OpenAPI) идёт отдельной задачей и не красит AC сам по себе. Файл контракта: [daas-core.yaml](../contracts/openapi/daas-core.yaml) и [llm-bridge.yaml](../contracts/openapi/llm-bridge.yaml). Выбор раннера фиксирует задача, которая первой кладёт код в `tests/contract/`. Замена допустима, если она валидирует статус и схему и не подменяет проверки AC.

Сообщения очереди, которые порождает интеграционный тест, сверяются с каналом [daas-rabbitmq.yaml](../contracts/asyncapi/daas-rabbitmq.yaml): имя события и обязательные поля payload. Сам файл AsyncAPI уже проверяет job `contracts` в `.github/workflows/docs.yml`.

Правило выбора стенда:

- поведение core, analyzer, резолвера, батчера и outbox - testcontainers (Postgres 16, RabbitMQ 4, Qdrant v1.12.5, те же образы, что в [compose.md](../specs/daas-infra/compose.md));
- llm-mock, llm-bridge и бинарник ci-runner против поддельного HTTP - отдельный процесс;
- всё, где AC называет профиль test, Nginx, `file:///demo` или браузер - compose проекта `daas`.

Общий разбор событий лежит в будущем `tests/contract/asyncapi/` и вызывается из тестов, а не заменяет их строки.

## 4. Режимы LLM

Переменная `DAAS_LLM_PROVIDER`: `mock`, `bridge`, `real`. Дефолт спеки - `mock` ([ADR-0024](../adr/0024-llm-provider-mock.md)).

| Режим в матрице | Когда | Ключ |
| --- | --- | --- |
| `none` | Тест не вызывает модель: API core, git, CI, UI-оболочка без генерации, часы, шифрование | не нужен |
| `mock` | Массовые тесты и обязательный CI | не нужен, мок ключ не проверяет |
| `bridge` | Узкий набор ниже | не нужен: эмбеддинги bridge в этих тестах в режиме deterministic, не `remote` |
| `real` | Приёмка качества документации | только переменная окружения `DAAS_LLM_API_KEY` |

`real` ходит в OpenAI-совместимый API. База по умолчанию `https://api.timeweb.ai/v1` (`DAAS_LLM_BASE_URL`). Ключ не пишется в репозиторий, логи, трейс, ответ API, фикстуру, текст ошибки, отчёт теста и описание issue. Тест имеет право напечатать только факт «переменная не пуста». Значение, префикс Bearer и хвост ключа не печатаются. В git нет `.env`.

Узкий набор `bridge` (не массовый e2e):

- AC-ANALYZER-017 - analyzer уже сделал ack, job в `waiting_llm`, шаг ещё не `succeeded`;
- AC-INFRA-007, AC-INFRA-008, AC-INFRA-009, AC-INFRA-010 - протокол моста: inbox, идемпотентный ответ, 422 схемы, просроченный deadline.

Ответ моста в этих тестах кладёт сам тест (файл или HTTP). Внешний бот для обязательного прогона не требуется. Отдельного AC «бот довёл init до succeeded» в теге нет.

`real` в матрице только у AC-E2E-014. Метка запуска `real-llm`. Прогон вне обязательного CI и обязателен для релиза. AC-E2E-013 проверяет то же качество на A, B и C, но на `mock`.

Повторы модели не смешивать с тестами. Бюджет `DAAS_LLM_MAX_RETRIES=3` значит 4 вызова роли и затем 4 вызова FALLBACK ([ADR-0018](../adr/0018-llm-retry-timeout-fallback.md)). Коды 401 и 403 fallback не включают.

## 5. Стенд

Профиль `test` задаёт `DAAS_PROFILE=test`, `DAAS_LLM_PROVIDER=mock`, `DAAS_CLOCK_NOW=2026-12-02T00:00:00Z`. Порог `DAAS_STALE_AFTER_DAYS` остаётся 90. Коммит демо датирован `2026-12-01` и на этих часах свежий. Тесты не читают системные часы.

Перед каждым сквозным сценарием:

1. Заново выполнить `scripts/init-demo-repos.sh`. Каталог `.demo-work` сценарии не делят.
2. Поднять compose с пустым томом Postgres.
3. Ходить в API и браузер через `http://127.0.0.1:8080`.

Любое ожидание job, resolve и healthy имеет предел из AC. Превышение предела - падение теста, не зависание.

Лимиты памяти compose ([ADR-0039](../adr/0039-compose-memory.md)): базовый профиль 3584m, профиль test добавляет 512m, вместе 4096m. На Docker VM около 8 ГБ эта сумма помещается, но k6, кэш страниц и рабочий набор Qdrant на 2000 сервисов живут поверх лимита. Нагрузочный сценарий не запускают рядом с Playwright и вторым compose. Пороги ADR-0043 из-за размера VM не снижают. Прогон, который убит по памяти раньше замера, не является ни успехом, ни провалом порога: его пишут как блокер окружения. Приёмка AC-CORE-039 - прогон, где лимиты контейнеров соблюдены и k6 идёт на хосте (CI `ubuntu-latest` или VM, в которой процесс не убит).

Часы «91 день» задают своим `DAAS_CLOCK_NOW` внутри профиля test. Ветка AC-CORE-026 «профиль не test, переменная часов не читается» идёт отдельно, на testcontainers, без профиля test.

## 6. Тестовые данные

Источник демо без `.git`: `demo-services/`. Рабочая копия: `./.demo-work`, в контейнере analyzer это `/demo`. Sha первого коммита сверяется с [init-shas.txt](../specs/demo-services/init-shas.txt). Автор коммита `daas-demo <demo@daas.local>`, дата `2026-12-01T00:00:00+00:00`, сообщение `init`.

Демо A, B и C ([overview](../specs/demo-services/overview.md)):

| Сервис | Тенант | repo_url | Что обязано найтись |
| --- | --- | --- | --- |
| checkout, это A | shop | `file:///demo/a-checkout` | HTTP на inventory, gRPC на billing, БД `checkout` |
| inventory, это B | shop | `file:///demo/b-inventory` | producer RabbitMQ топика `stock.reserved`, БД `inventory` |
| billing, это C | payments | `file:///demo/c-billing` | consumer того же топика, HTTP на `fraud-detector.internal:8080`, БД `billing_db` (postgresql) |

Процессы `demo-a:8080`, `demo-b:8080`, `demo-c:9090` отвечают телом `ok` и не заменяют git-клон.

Отдельной демо-фикстуры Kafka в теге нет. ADR-0044 разрешает `broker_protocol=kafka`, демо и мок задают только `rabbitmq`. Тест Kafka не выдумывается.

Online Boutique: 10 сервисов, `loadgenerator` не регистрируется, тенант `boutique`, `file:///demo/boutique/{имя}`, ключ фикстуры равен имени. Пин рёбер `5b608cb1dfe317d05e4f1bb8c99b7618452fde87` ([online-boutique.md](../specs/demo-services/online-boutique.md)). У cartservice узел `redis db`. Связи, которых нет в tree-sitter (C# и отсутствующий `REDIS_ADDR`), приходят из фикстуры мока.

Нагрузка и отрицательные фикстуры:

- `file:///demo/load/svc-01` .. `svc-10`, ключи мока `svc-01` .. `svc-10`;
- `svc-schema-fail`: репозиторий `file:///demo/a-checkout`, своя фикстура `mocks/llm-mock/fixtures/svc-schema-fail/documentation.json`, отдельного git-клона нет;
- `fraud-detector`: тенант payments, `file:///demo/fraud-detector`, отпечаток `http_host=fraud-detector.internal:8080`;
- [seed_mcp_star.sql](../../scripts/seed_mcp_star.sql): тенант star, сервис center, соседи n-001..n-201. Мок и фикстуры `n-*` не используются;
- алиасы резолвера: [alias-fixtures.md](../specs/demo-services/alias-fixtures.md);
- каталог 2000 сервисов: файл `daas-core/tests/load/seed.sql`, seed 2000, 10 тенантов, 2 интеграции на сервис. Файл создаёт задача core, в этот репозиторий его не копируют;
- граф 500 узлов: `daas-frontend/src/graph/fixtures/graph-500.json`, 500 узлов, 700 рёбер, seed 500. Тоже живёт в репозитории frontend.

Фикстуры мока: `mocks/llm-mock/fixtures`. Ключ заголовка `X-Daas-Fixture-Key` выбирает каталог, иначе берётся общий файл схемы. Для checkout обязательны `triage.json` (class local, раздел overview), `minimal_edit.json` и `documentation.json` со словом «заказ».

`tests/fixtures/` хранит только тела, которые собирает сам тест: очередь `/__mock/script`, битый JSON, git-заглушка `testdata/git-reject-auth`. Копию `demo-services` туда не кладут.

## 7. Ключевые сценарии

Ниже сценарии, которые план считает сквозными. Полный список из 208 строк - в матрице. Один AC может входить в несколько сценариев.

### Межтенантное ребро и подсветка

checkout в shop вызывает billing в payments. `GET /api/v1/graph` при `tenant_id` shop отдаёт узел billing с `foreign=true` (AC-CORE-015). В Playwright у узла класс `foreign-tenant` и бейдж payments (AC-E2E-002, AC-FRONTEND-013). Набор рёбер AC-E2E-001 не зависит от порядка init.

### Заглушка и замена

Пока fraud-detector не заведён, у billing пунктирный узел с текстом «не инициализирован» (AC-E2E-003, AC-FRONTEND-006). Регистрация сервиса с тем же отпечатком заменяет заглушку шагом 2 ResolveJob. От SSE `job.succeeded` до SSE `resolver.stub.replaced` не больше 10 с (AC-E2E-004, AC-CORE-025). Ручная связь одной заглушки не трогает вторую (AC-CORE-023, AC-FRONTEND-018). Удаление цели возвращает заглушку (AC-CORE-024). Неоднозначная заглушка показывает обоих кандидатов и не выбирает цель (AC-FRONTEND-022, AC-CORE-034, AC-CORE-037).

### Брокерные рёбра при любом порядке

Ребро идёт от producer к consumer. Топик `stock.reserved`, протокол `rabbitmq`. Два consumer дают два ребра, заглушка `ambiguous` для топика не создаётся (AC-CORE-064, AC-CORE-067, [ADR-0049](../adr/0049-broker-edge-direction.md), [ADR-0042](../adr/0042-fingerprint-ambiguity.md)).

Порядок init:

- inventory раньше billing: сначала заглушка `topic:stock.reserved`, ResolveJob billing её снимает (AC-CORE-065);
- billing раньше inventory: ResolveJob inventory строит ребро сразу (AC-CORE-066);
- оба порядка дают один и тот же граф AC-E2E-001.

Шаг integrations записывает `kind=broker` и `broker_protocol=rabbitmq` (AC-ANALYZER-046).

### Инкрементальное обновление через эмулятор CI

Документация checkout уже построена на commit A. Тест делает commit B, шлёт sha через `POST /emulate/push` (AC-INFRA-011). Job update завершается не позже 60 с, slug `overview` меняется, last documented sha равен `git rev-parse` commit B (AC-E2E-005). Несжатый diff меньше 524288 байт и файлов меньше 80, иначе это уже полный реанализ (AC-CORE-009).

Рядом живут контрактные шаги раннера: порядок GET сервиса и last-documented-sha (AC-CIRUNNER-001), тело с `diff_gzip_base64` (AC-CIRUNNER-002), чужая ветка без POST (AC-CIRUNNER-003, AC-CIRUNNER-007), код выхода, если core не готов (AC-CIRUNNER-005, AC-CIRUNNER-008). Workflow CI раннера (AC-CIRUNNER-012) содержит job lint, job unit с порогом 80% statements пакетов internal и job сборки образа linux/amd64 и linux/arm64. Владелец критерия - T-CI-000.

### Батчинг частых коммитов

Три реальных коммита одного сервиса с паузой меньше 10 с дают один job update, `head_sha` равен третьему, окно закрывается не позже 30 с тишины (AC-E2E-012). Это меньше дефолтного окна `DAAS_UPDATE_BATCH_WINDOW_SEC=30`, поэтому тест задаёт паузу явно и проверяет границу.

Остальные границы батчера, уже как интеграция core:

- два sha с паузой меньше 30 с - один job (AC-CORE-007);
- новый sha при `running` не кладёт второй `job.update`, пока первый не кончился (AC-CORE-008, AC-CORE-030);
- 20-й коммит закрывает окно сразу, 21-й открывает новый job (AC-CORE-056);
- поток дольше 120 с закрывает окно без тишины (AC-CORE-057);
- второй POST заменяет `diff_gzip` и статус файла (AC-CORE-063).

### Сбой LLM, ретраи, DLQ, админка

Скрипт мока на схему documentation: 4 элемента role ANALYSIS и 4 элемента role FALLBACK с `error=schema_fail` (AC-INFRA-021, AC-ANALYZER-052). Init `svc-schema-fail` не позже 90 с падает с `LLM_SCHEMA`, attempt не растёт, sha не сдвигается, строка есть в `/admin/dlq` (AC-E2E-010). `DELETE /__mock/script` и POST retry из админки доводят тот же сервис до `succeeded` не позже 60 с.

Соседние проверки того же контура:

- четыре 429 и затем валидный FALLBACK (AC-ANALYZER-007);
- 401 не вызывает FALLBACK (AC-ANALYZER-008);
- исчерпание схемы на minimal-edit пишет DLQ и не двигает sha (AC-ANALYZER-022);
- retry job с attempt 4 и отказ при attempt 5 (AC-CORE-019);
- retry и discard строки DLQ (AC-CORE-022, AC-FRONTEND-016, AC-FRONTEND-017).

### Устаревшие сервисы

Профиль test держит часы `2026-12-02`, коммит `2026-12-01` свежий. AC-E2E-011 делает в копии `.demo-work/a-checkout` коммит с `archived=true` в `daas-meta.json`. Узел checkout становится stale: opacity 0.45 и текст «документация может быть неактуальна» (также AC-FRONTEND-014).

Отдельные ветки часов:

- `DAAS_CLOCK_NOW` на 91 день позже `last_commit_at` и профиль test: `staleness=stale`, `staleness_reason=no_commits` (AC-CORE-026, AC-ANALYZER-044);
- `archived=true` при часах на 1 день позже коммита: причина `archived` (AC-CORE-026);
- профиль не test: `DAAS_CLOCK_NOW` не читается (AC-CORE-026).

## 8. Качество сгенерированной документации

Два слоя.

Слой валидатора (интеграция analyzer, режим mock):

- доля кириллицы вне кода меньше 0.5 при 20 и более буквах даёт `RUSSIAN_RATIO` и не пишет раздел; 19 букв проверку пропускают; доля 0.5 пишет раздел (AC-ANALYZER-004);
- `source_ref` на файл, которого нет в клоне, откатывает транзакцию (AC-ANALYZER-005);
- битый mermaid сохраняется как есть и не роняет job (AC-ANALYZER-041, [ADR-0050](../adr/0050-mermaid-saved-as-is.md));
- паспорт не получает значения env, только имена (AC-CORE-012, [ADR-0031](../adr/0031-no-secret-env-values.md)).

Слой чтения готовой документации (уровень `docs-quality`):

| Проверка | mock, AC-E2E-013 | real, AC-E2E-014 |
| --- | --- | --- |
| Доля кириллицы вне кода | не меньше 0.5 у каждого раздела A, B и C | не меньше 0.5 у каждого раздела checkout |
| Полнота разделов | есть slug `overview` | разделы построены, job `succeeded` |
| Паспорт | непустой stack; databases checkout, inventory, billing_db | непустые stack и databases, среди них db checkout |
| Интеграции и типы | kind совпадают с таблицами service-a, service-b, service-c; у inventory брокер `stock.reserved` | есть http на inventory, grpc на billing, db checkout |
| Бюджет | фикстура, токены не ограничивают приёмку | сумма `token_usage` не больше 200000 |
| Заглушка и чужой тенант | проверяются сценариями раздела 7, не этим AC | не входят в 014 |

UI дополнительно показывает заголовок, таблицу, callout и код (AC-FRONTEND-011), не роняет панель на битом mermaid (AC-FRONTEND-012) и не даёт редактировать markdown вне админки (AC-FRONTEND-021).

## 9. Нагрузка

Числа только из ADR-0043. Превышение - падение.

| AC | Сценарий | Порог |
| --- | --- | --- |
| AC-CORE-039 | k6 на хосте, не в контейнере, 50 VU, 5 минут, think time 1 с, `http://127.0.0.1:8080`. Доля запросов: 40% список, 30% паспорт, 20% граф, 10% поиск. Фикстура 2000 сервисов в 10 тенантах, 4000 рёбер | p95 списка, паспорта и search меньше 500 мс; p95 graph меньше 2000 мс; доля не-2xx меньше 1% |
| AC-CORE-011 | analyzer остановлен, 100 валидных POST updates равномерно за 60 с | каждый ответ 202, p95 меньше 200 мс |
| AC-E2E-009 | 10 сервисов svc-01..svc-10, по 10 реальных коммитов, 100 POST за 60 с, mock-фикстуры | все 202, p95 меньше 200 мс; через 180 с после последнего POST каждый job `succeeded` или `failed`; DLQ без этих job |
| AC-FRONTEND-004 | раскладка ELK фикстуры 500 узлов и 700 рёбер на раннере CI без браузера; затем Playwright, viewport 1280 на 720 | координаты всем 500 узлам быстрее 3000 мс; от navigationStart до ненулевых координат в DOM меньше 5 с; за 3 с pan на 200 px не больше 2 записей longtask (запись короче 50 мс браузер не отдаёт, ноль записей - успех) |

Функциональная часть AC-FRONTEND-004 (20 узлов, ELK один раз, ортогональные рёбра, повторный drag без ELK) живёт в Playwright-файле того же AC. Замер 3000 мс - второй файл того же AC, без браузера. Оба обязательны, чтобы критерий стал зелёным.

k6 для AC-CORE-039 и AC-CORE-011. AC-E2E-009 готовит git-коммиты кодом pytest в `tests/load/` и сам мерит p95: переносить подготовку коммитов в k6 не нужно.

## 10. Каталог tests

Каталог появится вместе с первым кодом тестов. Сейчас его нет, и CI не запускает pytest по пустому дереву.

```text
tests/
  contract/                 файлы, схемы, состав workflow
    core/
    analyzer/
    frontend/
    ci-runner/
    mcp/
    infra/
    asyncapi/               разбор payload, не отдельный AC
  integration/
    core/
    analyzer/
    ci-runner/
    mcp/
    infra/
  e2e/
    api/                    pytest через Nginx
    ui/                     Playwright
  load/
    core/                   k6
    frontend/               замер раскладки, если он не в ui
    e2e/                    100 коммитов
  docs-quality/
    e2e/
  fixtures/                 только собранные тестом тела
```

Фикстуры продукта остаются на своих местах: `mocks/llm-mock/fixtures`, `demo-services`, `scripts/seed_mcp_star.sql`.

## 11. Имена

Идентификатор теста: `T-<МОДУЛЬ>-<НОМЕР AC>-<НОМЕР СЛУЧАЯ>`. Пример: `T-CORE-001-01`. Это не идентификатор задачи бэклога. Задача `T-CORE-001` и тест `T-CORE-001-01` - разные вещи. Номер в середине совпадает с номером AC.

Второй файл одного AC получает `-02`. Сейчас такой файл один: `T-FRONTEND-004-02`, замер раскладки 500 узлов.

Файл:

- pytest: `tests/<уровень>/<модуль>/test_ac_<модуль>_<номер>.py`;
- Playwright: `tests/e2e/ui/<модуль>/ac-<модуль>-<номер>.spec.ts`;
- k6: `tests/load/<модуль>/ac-<модуль>-<номер>.js`.

Имя функции pytest содержит `ac_<модуль>_<номер>`. Маркер: `@pytest.mark.ac("AC-CORE-001")`. Заголовок теста Playwright начинается с AC-ID. У k6 в `options.tags.ac` стоит тот же AC-ID.

Задача бэклога ссылается на AC, тест ссылается на AC. Если у AC несколько задач, строка матрицы перечисляет все, а тест становится зелёным, когда выполнены все части. Промежуточная задача не переводит статус AC в `passed`. У каждого AC ровно одна задача-владелец, после которой тест можно выполнить целиком. Остальные задачи в `ac_ids` только ссылаются. Правило и явные владельцы: [engineering-standards.md](../engineering-standards.md), раздел 12.

Файл приёмки и репозиторий задачи иногда расходятся. AC-CORE-062 (узел database после шага integrations) записан на T-AN-010 в daas-analyzer. AC-INFRA-022 (safe.directory при clone) записан на T-AN-004 в daas-analyzer. Канонический путь теста всё равно в этом репозитории, в колонке «Файл».

Статусы строки: `planned`, `ready`, `passed`, `failed`, `blocked`, `skipped`. Этот план ставит всем `planned`: файла теста ещё нет. `skipped` не годится для релиза. AC-ANALYZER-018 не пропускают: сторожевой тест проверяет, что в analyzer нет своего reaper, и что heartbeat не пишется, когда job уже не в running и не в waiting_llm. Повтор зависшего job доказывает AC-CORE-055.

## 12. Запуск

Локально, уже сейчас:

```bash
python3 scripts/check_traceability.py
python3 scripts/check_docs.py
bash scripts/init-demo-repos.sh
docker compose -p daas --profile test up -d
```

`check_traceability.py` читает локальный тег `spec-v1.1`. Если тега нет, команда сверяет рабочее дерево и печатает предупреждение. Если тег есть, а `spec_commit` нет, команда предупреждает и сверяет приёмку с тегом. Шаг CI отличает отсутствие тега на origin от сбоя fetch: сбой роняет job. Правила: [ci.md](../ci.md).

Локально, когда появятся тесты:

```bash
pytest tests/contract tests/integration
pytest tests/e2e/api tests/docs-quality
npx playwright test tests/e2e/ui
k6 run tests/load/core/ac-core-039.js
k6 run tests/load/core/ac-core-011.js
pytest tests/load/e2e/test_ac_e2e_009.py
```

Переменные mass-прогона: `DAAS_LLM_PROVIDER=mock`, `DAAS_PROFILE=test`, `COMPOSE_PROJECT_NAME=daas`. Для AC-E2E-014: `DAAS_LLM_PROVIDER=real` и `DAAS_LLM_API_KEY` в окружении процесса. Команда запуска ключ в аргументах не содержит.

CI сейчас. В job `contracts` файла `.github/workflows/docs.yml` шаг после установки зависимостей спрашивает origin о теге `spec-v1.1`. Если тег есть, шаг делает `git fetch --force origin +refs/tags/spec-v1.1:refs/tags/spec-v1.1` и запускает `python3 scripts/check_traceability.py`. Force перезаписывает локальный тег, который checkout уже положил при пуше тега. Отсутствие тега этот шаг не роняет. Ошибка ls-remote или fetch роняет шаг. Отдельный job не заводится: пустой `tests/` ронял бы pytest кодом «тестов нет».

CI, когда появится код тестов (это описание, не текущий workflow):

| Job | Когда | Что |
| --- | --- | --- |
| contract, integration | каждый PR | pytest соответствующих каталогов, testcontainers |
| e2e-mock | main и метка прогона e2e | compose `-p daas --profile test`, API, Playwright, docs-quality на mock |
| bridge | отдельный job, не внутри mock | пять AC из раздела 4 |
| load-short | PR | AC-CORE-011 |
| load-full | по расписанию, не на каждый PR | AC-CORE-039 (5 минут, 50 VU) и AC-E2E-009 |
| real-llm | `workflow_dispatch`, секрет `DAAS_LLM_API_KEY` | только AC-E2E-014 |

Секрет в лог шага не выводят. `echo` ключа запрещён. Маскирование GitHub не заменяет запрет: тест сам не печатает значение.

AC-INFRA-001 требует чистый Docker на arm64. Прогон на `ubuntu-latest` (amd64) его не закрывает.

## 13. Вход, выход, релиз

Вход в прогон области:

- тег `spec-v1.1` доступен, `check_traceability.py` зелёный;
- для стенда: Docker, свежий `init-demo-repos.sh`, пустой том Postgres, проект `daas`, профиль test;
- для нагрузки: k6 на хосте, сид поднят, analyzer остановлен только там, где это говорит AC-CORE-011;
- для real: ключ задан окружением, в команде и в логах его нет;
- открытый дефект severity `critical` по этой области не прячут повторным прогоном.

Выход из прогона области:

- у каждого AC области статус теста `passed` либо заведён issue (раздел 14);
- обязательный CI коммита зелёный;
- в артефактах нет секретов.

Релиз тега приёмки (не этот PR):

- все 208 AC в статусе `passed`, включая AC-E2E-014 прогона `real-llm` и AC-INFRA-001 на arm64;
- нет открытых issues с меткой `bug` и severity `critical` или `major`;
- обязательный CI релизного коммита зелёный;
- матрица и тег спеки, по которому она собрана, совпадают: `check_traceability.py` зелёный.

Срез S1 из [delivery-plan.md](../delivery-plan.md) остаётся воротами MVP и не отменяет остальные AC.

## 14. Дефекты

Дефект - расхождение со спекой, а не с мнением прогона. Issue в `t1menar/daas-infra` по шаблону [.github/ISSUE_TEMPLATE/bug.yml](../../.github/ISSUE_TEMPLATE/bug.yml).

Обязательно в issue:

- заголовок начинается с `[bug]`;
- метки `bug` и метка сервиса из [tracker.md](../tracker.md): `svc:core`, `svc:analyzer`, `svc:frontend`, `svc:ci-runner`, `svc:mcp`, `svc:infra`;
- поле AC-ID;
- версия спеки: тег `spec-v1.1`;
- Given / When / Then, который упал, и ссылка на прогон;
- строка `severity: critical`, `major`, `minor` или `trivial`.

Модуль E2E получает `svc:infra` и, если падение локализовано, вторую метку сервиса. В теле перечисляют все затронутые AC-ID.

Severity:

| Значение | Когда | Релиз |
| --- | --- | --- |
| critical | чужие данные тенанта показаны как свои, секрет в логе или ответе, потеря данных, стенд не поднимается | блокирует |
| major | AC не выполнен, неверное ребро, неверный статус job, порог превышен | блокирует |
| minor | дефект вне текста AC | не блокирует |
| trivial | опечатка в журнале теста | не блокирует |

Отдельных меток severity в трекере нет. Пока их нет, источник правды - строка в теле. Метки `bug` и `svc:*` описаны в tracker.md. Если у токена нет права создать метку, строка `labels: bug, svc:core` всё равно пишется в теле, а метку вешает тот, у кого право есть.

В issue не кладут ключ, ciphertext, deploy-токен, полный diff и тело промпта.

Один повтор прогона отделяет сбой раннера от дефекта. Второй провал по тому же AC - issue, а не серия перезапусков до зелёного.

Канонические задачи e2e - issues #74, #75, #76, #77. Issues #79, #80, #81, #82 повторяют их и в матрицу не входят. Новый дефект не вешают на дубль.

## 15. Риски

| Риск | Что делаем |
| --- | --- |
| Docker VM около 8 ГБ и сценарий 2000 сервисов | Нагрузку не смешивают с UI. Порог не снижают. OOM до замера - блокер окружения, не провал ADR-0043 |
| AC-INFRA-001 только на arm64 | В матрице стенд compose, прогон на arm64. amd64 обязателен только для сборки образов и этот AC не закрывает |
| Real LLM плавает и тратит бюджет | Только AC-E2E-014, вне обязательного CI, потолок 200000 токенов |
| Мост ждёт ответ до 900 с | Узкий job bridge, в массовый mock не входит |
| Порядок init меняет момент появления ребра | AC-E2E-001, AC-CORE-065 и AC-CORE-066 гоняют оба порядка |
| Системные часы уезжают от даты демо | Профиль test фиксирует `DAAS_CLOCK_NOW`, тесты порога задают часы сами |
| Фикстура Boutique не совпадёт с парсером C# | Рёбра берутся из фикстуры мока, как написано в спеке демо |
| Дыры в номерах AC | Номера помечены строками «изъят» без заголовка и не переиспользуются. В матрицу их не добавляют |
| Один AC на нескольких issues | Строка перечисляет все issues. Статус `passed` только когда тест зелёный целиком |
| Дубли e2e-issues #79-#82 | Матрица ссылается на #74-#77 |
| Секрет в отчёте | Запрет печатать `DAAS_LLM_API_KEY`, проверка `check_docs.py` на шаблоны секретов |
| Пороги Playwright зависят от раннера | Числа AC не меняют. Нестабильный long task на слабом раннере - повод чинить тест или раннер, не порог |
| Qdrant ограничен 1024m | Это лимит спеки. Если 2000 сервисов не влезают в лимит на любом подходящем хосте, это дефект продукта, а не повод поднять лимит из теста |

## 16. Что этот шаг не делает

Не пишет тесты, не ставит статус AC в `passed`, не меняет `docs/PROJECT_STATE.md`, `docs/backlog.md` и `docs/backlog.yaml`, не меняет спеку. Единственное изменение CI - шаг проверки матрицы в существующем job `contracts`.
