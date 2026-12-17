# Приёмка daas-infra

### AC-INFRA-001

Given чистый docker на arm64
When поднят compose без профиля
Then не позже 120 с postgres, qdrant, rabbitmq и nginx healthy, GET /healthz nginx возвращает 200. Превышение 120 с - провал

### AC-INFRA-002

Given профиль test
When compose поднят
Then отвечают llm-mock, llm-bridge, ci-emulator и процессы демо A, B, C внутри сети

### AC-INFRA-003

Given nginx
When запросы идут на /api/healthz, /mcp/healthz и /bridge/healthz в профиле test
Then каждый попадает в свой сервис, а / отдаёт фронтенд

### AC-INFRA-004

Given дерево репозитория
When ищут файлы .env кроме .env.example
Then таких файлов нет, в .env.example только пустое поле ключа и плейсхолдер change-me

### AC-INFRA-005

Given фикстура project_map
When POST /v1/chat/completions со схемой project_map
Then content ответа парсится в JSON, который проходит схему
When POST /v1/embeddings с текстом checkout
Then вектор длины 1024

### AC-INFRA-006

Given заголовок X-Daas-Mock-Error
When значение 429, 500, timeout или invalid_json
Then мок отвечает соответствующим кодом или телом, а следующий запрос без заголовка снова отдаёт фикстуру

### AC-INFRA-007

Given bridge
When analyzer-совместимый POST /v1/chat/completions
Then в inbox появляется один json с id, ролью, моделью, messages и deadline

### AC-INFRA-008

Given запрос в inbox
When валидный ответ кладут файлом и тот же content шлют HTTP повторно
Then первый источник завершает chat 200, второй получает idempotent_replay=true

### AC-INFRA-009

Given ответ не проходит схему project_map
When POST /bridge/answer/{id}
Then 422 BRIDGE_SCHEMA, файл запроса остаётся в inbox

### AC-INFRA-010

Given deadline в прошлом
When фон моста делает цикл
Then запрос лежит в archive/expired, chat-клиент получает 504, поздний answer получает 409

### AC-INFRA-011

Given core принимает updates
When POST /emulate/push с валидным телом
Then core ответил 202 и эмулятор вернул этот же статус

### AC-INFRA-012

Given каталоги demo-services/a-checkout, b-inventory и c-billing уже созданы задачами демо
When тест выполняет `rg -n -e 'http://inventory:8080/v1/reservations' -e 'billing.Billing/Charge' -e 'stock.reserved' -e 'fraud-detector.internal:8080' demo-services`
Then код выхода 0 и каждая из четырёх строк найдена хотя бы один раз

### AC-INFRA-013

Given compose.yaml базового профиля
When читают deploy.resources.limits.memory
Then postgres 512m, qdrant 1024m, rabbitmq 384m, nginx 64m, core 256m, analyzer 1024m, frontend 64m, mcp 256m

### AC-INFRA-014

Given compose.yaml с профилем test
When читают deploy.resources.limits.memory сервисов профиля
Then llm-mock 128m, llm-bridge 128m, ci-emulator 64m, demo-a 64m, demo-b 64m, demo-c 64m

AC-INFRA-015: изъят. Номер пропущен при нумерации, критерия с этим номером не было, номер не переиспользуется.

### AC-INFRA-016

Given заголовок X-Daas-Fixture-Key=checkout и схема integrations
When POST /v1/chat/completions
Then content взят из fixtures/checkout/integrations.json, а не из общего fixtures/integrations.json
Given ключа нет в каталоге
Then берётся общий файл схемы

AC-INFRA-017: изъят. Номер пропущен при нумерации, критерия с этим номером не было, номер не переиспользуется.

### AC-INFRA-018

Given профиль test
When analyzer смотрит /demo/a-checkout и demo-a, demo-b, demo-c запущены
Then каталог виден, POST сервиса с repo_url file:///demo/a-checkout отвечает 202
When POST с repo_url file:///tmp/secret
Then 400 VALIDATION_ERROR
When GET http://demo-a:8080/healthz, http://demo-b:8080/healthz и http://demo-c:9090/healthz из сети daas
Then каждый ответ 200 и тело ok

### AC-INFRA-019

Given исходники в demo-services без каталога .git
When хост запускает scripts/init-demo-repos.sh
Then в .demo-work у a-checkout, b-inventory, c-billing, fraud-detector, десяти boutique и svc-01..svc-10 есть коммит, и sha совпадают с docs/specs/demo-services/init-shas.txt

### AC-INFRA-020

Given фикстуры mocks/llm-mock/fixtures
When python3 scripts/check_fixture_refs.py
Then код выхода 0: каждый путь существует в каталоге своего ключа, end_line не больше числа строк, JSON проходит схему

### AC-INFRA-021

Given POST /__mock/script с одним элементом model_role ANALYSIS, schema documentation, error schema_fail
When два POST /v1/chat/completions этой роли и схемы
Then первый ответ schema_fail, второй берёт фикстуру
When DELETE /__mock/script
Then очередь пуста
Given заголовок X-Daas-Mock-Error равен 401, затем 403
Then мок отвечает этими кодами, а следующий запрос без заголовка снова отдаёт фикстуру

### AC-INFRA-022

Given образ analyzer выполнил git config --system --add safe.directory '*' и /demo смонтирован с чужим uid
When процесс клонирует file:///demo/a-checkout
Then код git равен 0, в stderr нет dubious ownership
