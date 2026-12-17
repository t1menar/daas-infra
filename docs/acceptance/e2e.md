# Сквозная приёмка

Стенд: compose с профилем test, `DAAS_LLM_PROVIDER=mock`, фикстуры мока по ключу сервиса из [../specs/mocks/llm-mock.md](../specs/mocks/llm-mock.md).

Любое ожидание job или resolve имеет предел. Превышение предела - провал, не зависание теста.

Проверка графа ниже - `GET /api/v1/graph`, если не сказано Playwright.

### AC-E2E-001

Given пустые тенанты
When создают shop и payments, заводят checkout, inventory и billing из demo-services
Then каждый job init переходит в succeeded не позже 60 с, весь сценарий не позже 180 с
Then в графе есть ребро checkout-inventory kind http, checkout-billing kind grpc, inventory-billing kind broker с broker_protocol rabbitmq и топиком stock.reserved, узлы БД с label `checkout db` и `inventory db`

### AC-E2E-002

Given выбран тенант shop, проверка Playwright
When граф открыт
Then у узла billing класс foreign-tenant и бейдж payments

### AC-E2E-003

Given billing инициализирован не позже 60 с, сервиса fraud-detector нет
When граф открыт в Playwright
Then есть узел с пунктирной рамкой и текстом «не инициализирован» и ребро от billing

### AC-E2E-004

Given заглушка fraud-detector
When регистрируют сервис с тем же http_host
Then job.resolve завершается не позже 10 с, заглушка исчезла, ребро ведёт на сервис. Превышение 10 с - провал

### AC-E2E-005

Given repo_url checkout равен file:///demo/a-checkout, тест в этом каталоге делает commit A и запоминает sha, документация построена на этом sha, фикстура mock для ключа checkout отдаёт triage local и minimal_edit раздела `overview`
When тест меняет README, делает commit B в том же каталоге, шлёт sha commit B через эмулятор, несжатый diff меньше 524288 байт и файлов меньше 80
Then job update succeeded не позже 60 с, slug `overview` изменился, last documented sha равен sha commit B из git rev-parse

### AC-E2E-006

Given тенант boutique и десять сервисов Online Boutique на коммите 5b608cb1dfe317d05e4f1bb8c99b7618452fde87, фикстуры мока по именам сервисов
When init всех запущен
Then каждый init succeeded, все десять укладываются в 10 минут, иначе провал
Then есть 7 gRPC-рёбер frontend (cart, productcatalog, currency, recommendation, ad, checkout, shipping) и 6 gRPC-рёбер checkoutservice (cart, productcatalog, currency, shipping, payment, email), ребро recommendation -> productcatalog, узел БД redis у cartservice, уверенность этих рёбер не ниже medium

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

Given 10 сервисов демо и boutique уже инициализированы на mock, временные git-клоны
When за 60 с равномерно, по 10 реальных коммитов на сервис, шлются 100 POST updates
Then каждый ответ 202, p95 меньше 200 мс
Then через 180 с после последнего POST каждый принятый job в succeeded или failed, в DLQ нет сообщений этих job

### AC-E2E-010

Given mock-скрипт заставляет шаг documentation вернуть 500 после повторов
When init checkout
Then не позже 90 с job failed, last_documented_sha прежний, в /admin/dlq есть строка, паспорт показывает «актуальна на sha» этого sha либо «документация ещё не построена», если sha ещё null
When из админки POST retry и скрипт мока больше не ошибается
Then не позже 60 с тот же сервис succeeded

### AC-E2E-011

Given daas-meta.json демо с archived=true
When init завершился не позже 60 с и открыт граф в Playwright
Then узел stale, opacity 0.45 и виден текст «документация может быть неактуальна»

### AC-E2E-012

Given checkout инициализирован
When эмулятор шлёт 3 реальных коммита одного сервиса с паузой меньше 10 с
Then создан один job update, его head_sha равен третьему коммиту, окно закрылось не позже 30 с тишины

### AC-E2E-013

Given init A, B и C на mock завершился
When читают разделы и паспорт
Then у каждого раздела доля кириллицы вне кода не меньше 0.5, есть slug `overview`, паспорт содержит непустые stack и databases, у inventory есть broker stock.reserved, kind интеграций совпадают с таблицами service-a, service-b и service-c

### AC-E2E-014

Прогон вне обязательного CI. Метка запуска `real-llm`.

Given DAAS_LLM_PROVIDER=real, ключ задан, один сервис checkout из демо
When init
Then job succeeded, сумма token_usage не больше 200000, у каждого раздела доля кириллицы не меньше 0.5
