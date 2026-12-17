# Приёмка daas-infra

### AC-INFRA-001

Given чистый docker на arm64
When поднят compose без профиля
Then postgres, qdrant, rabbitmq и nginx healthy, GET /healthz nginx возвращает 200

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

Given исходники A, B и C
When их читает ревьюер по спеке демо
Then в A есть HTTP, gRPC-клиент и Postgres, в B есть HTTP, топик и Postgres, в C есть gRPC-сервер, потребитель топика и клиент fraud-detector.internal

### AC-INFRA-013

Given compose.yaml базового профиля
When читают deploy.resources.limits.memory
Then postgres 512m, qdrant 1024m, rabbitmq 384m, nginx 64m, core 256m, analyzer 1024m, frontend 64m, mcp 256m

### AC-INFRA-014

Given compose.yaml с профилем test
When читают deploy.resources.limits.memory сервисов профиля
Then llm-mock 128m, llm-bridge 128m, ci-emulator 64m, demo-a 64m, demo-b 64m, demo-c 64m
