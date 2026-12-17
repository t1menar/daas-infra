# Сквозная приёмка

Стенд: compose с профилем test, `DAAS_LLM_PROVIDER=mock`, `DAAS_PROFILE=test`, `DAAS_CLOCK_NOW=2026-12-02T00:00:00Z`, фикстуры мока по ключу сервиса из [../specs/mocks/llm-mock.md](../specs/mocks/llm-mock.md). Перед каждым сценарием хост заново запускает `scripts/init-demo-repos.sh`, а compose test поднимается с пустым томом Postgres. Сценарии не делят грязный `.demo-work`. Дата коммита демо остаётся `2026-12-01`, порог устаревания остаётся 90 дней. Сценарии не читают системные часы: свежесть считается от `DAAS_CLOCK_NOW`.

Рёбра AC-E2E-001, AC-E2E-004 и AC-E2E-006 появляются при любом порядке init. Их даёт ResolveJob из двух шагов, [ADR-0052](../adr/0052-resolve-job-scope.md): исходящие интеграции нового сервиса и пересчёт чужих заглушек по его отпечатку, алиасу или ключу `topic:T`.

Любое ожидание job или resolve имеет предел. Превышение предела - провал, не зависание теста.

`Ребро kind X` на `GET /api/v1/graph` значит `badge[X] >= 1`. Протокол, топик и направление проверяются `GET /api/v1/graph/pairs/{sourceServiceId}/{targetNodeId}/integrations`: у producer `direction=out`, у consumer того же топика `direction=in`.

### AC-E2E-001

Given пустые тенанты
When создают shop и payments, заводят checkout, inventory и billing из demo-services
Then каждый job init переходит в succeeded не позже 60 с, весь сценарий не позже 180 с
Then в графе есть ребро checkout-inventory kind http, checkout-billing kind grpc, inventory-billing kind broker с broker_protocol rabbitmq и топиком stock.reserved, узлы БД с label `checkout db`, `inventory db` и `billing_db db`. Тот же набор рёбер получается, если billing инициализирован раньше inventory

### AC-E2E-002

Given выбран тенант shop, проверка Playwright
When граф открыт
Then у узла billing класс foreign-tenant и бейдж payments

### AC-E2E-003

Given billing инициализирован не позже 60 с, сервиса fraud-detector нет
When граф открыт в Playwright
Then есть узел с пунктирной рамкой и текстом «не инициализирован» и ребро от billing

### AC-E2E-004

Given заглушка fraud-detector уже есть, её ключ совпадает с отпечатком `http_host=fraud-detector.internal:8080`
When в тенанте payments регистрируют сервис fraud-detector с repo_url file:///demo/fraud-detector и ключом фикстуры fraud-detector
Then шаг 2 ResolveJob этого сервиса заменяет заглушку. От SSE job.succeeded его init до SSE resolver.stub.replaced проходит не больше 10 с, ребро ведёт на сервис. Превышение 10 с - провал

### AC-E2E-005

Given repo_url checkout равен file:///demo/a-checkout, тест в этом каталоге делает commit A и запоминает sha, документация построена на этом sha, фикстура mock для ключа checkout отдаёт triage local и minimal_edit раздела `overview`
When тест меняет README, делает commit B в том же каталоге, шлёт sha commit B через эмулятор, несжатый diff меньше 524288 байт и файлов меньше 80
Then job update succeeded не позже 60 с, slug `overview` изменился, last documented sha равен sha commit B из git rev-parse

### AC-E2E-006

Given тенант boutique и десять сервисов из file:///demo/boutique/{имя}, repo_path пустой, ключ фикстуры равен имени сервиса, список рёбер взят с пина 5b608cb1dfe317d05e4f1bb8c99b7618452fde87
When init всех запущен
Then каждый init succeeded, все десять укладываются в 10 минут, иначе провал
Then есть 7 gRPC-рёбер frontend к cartservice, productcatalogservice, currencyservice, recommendationservice, adservice, checkoutservice и shippingservice, 6 gRPC-рёбер checkoutservice к cartservice, productcatalogservice, currencyservice, shippingservice, paymentservice и emailservice, ребро recommendationservice к productcatalogservice, у cartservice узел database с label redis db, уверенность этих рёбер не ниже medium. Рёбра те же, если сервис-цель закончил init раньше источника: это шаг 2 ResolveJob по отпечатку `grpc_service`

### AC-E2E-007

Given документация checkout содержит слово заказ
When поиск по тенанту shop с запросом checkout
Then первый элемент match_type=exact и service_name checkout
When поиск с запросом заказ
Then checkout есть среди первых 5 элементов и у этого элемента match_type=hybrid

### AC-E2E-008

Given граф демо
When MCP impact_analysis для checkout с depth 3
Then в ответе есть inventory и billing

### AC-E2E-009

Given десять сервисов svc-01..svc-10 с repo_url file:///demo/load/svc-01 .. file:///demo/load/svc-10, фикстуры мока по этим именам, init уже succeeded
When за 60 с равномерно, по 10 реальных коммитов в каждый из этих десяти клонов .demo-work, шлются 100 POST updates
Then каждый ответ 202, p95 меньше 200 мс
Then через 180 с после последнего POST каждый принятый job в succeeded или failed, в DLQ нет сообщений этих job

### AC-E2E-010

Given тенант shop и новый сервис svc-schema-fail, repo_url file:///demo/a-checkout, ключ фикстуры svc-schema-fail. Своя фикстура `mocks/llm-mock/fixtures/svc-schema-fail/documentation.json`. Скрипт мока содержит 4 элемента role ANALYSIS и 4 элемента role FALLBACK, схема documentation, error schema_fail. Число взято из ADR-0018: бюджет `DAAS_LLM_MAX_RETRIES=3`, то есть 4 вызова роли и затем 4 вызова FALLBACK
When init этого сервиса
Then не позже 90 с job failed с кодом LLM_SCHEMA, attempt не вырос, last_documented_sha прежний, в /admin/dlq есть строка, паспорт показывает «актуальна на sha» этого sha либо «документация ещё не построена», если sha ещё null
When DELETE /__mock/script и из админки POST retry
Then не позже 60 с тот же сервис succeeded

### AC-E2E-011

Given свежий прогон init-demo-repos.sh, сервис checkout тенанта shop, repo_url file:///demo/a-checkout. Тест в .demo-work/a-checkout заменил daas-meta.json на archived=true и сделал новый коммит
When init этого sha завершился не позже 60 с и открыт граф в Playwright
Then узел checkout stale, opacity 0.45 и виден текст «документация может быть неактуальна»

### AC-E2E-012

Given checkout инициализирован
When эмулятор шлёт 3 реальных коммита одного сервиса с паузой меньше 10 с
Then создан один job update, его head_sha равен третьему коммиту, окно закрылось не позже 30 с тишины

### AC-E2E-013

Given init A, B и C на mock завершился
When читают разделы и паспорт
Then у каждого раздела доля кириллицы вне кода не меньше 0.5, есть slug `overview`, паспорт содержит непустой stack. Непустой databases есть у checkout (имя checkout), inventory (имя inventory) и billing (имя billing_db, engine postgresql). У inventory есть broker stock.reserved. Kind интеграций совпадают с таблицами service-a, service-b и service-c

### AC-E2E-014

Прогон вне обязательного CI. Метка запуска `real-llm`.

Given DAAS_LLM_PROVIDER=real, ключ задан, один сервис checkout из демо
When init
Then job succeeded, сумма token_usage не больше 200000, у каждого раздела доля кириллицы не меньше 0.5, в паспорте непустые stack и databases, среди интеграций есть http на inventory, grpc на billing и db checkout
