# Матрица трассировки AC, тег spec-v1.1

Нормативный файл для скрипта - [traceability.yaml](traceability.yaml). Эта страница собрана из него и проверяется тем же скриптом. План прогона: [test-plan.md](test-plan.md).

Тег `spec-v1.1` ещё не поставлен. Критерии взяты из `docs/acceptance` рабочего дерева. Номера issues взяты из `docs/backlog.yaml`. Коммит тега записывается в матрицу, когда тег поставлен.

В матрице 208 AC. Десять критериев волны 5, семь критериев волны 6 и шесть критериев волны 7 в статусе `passed`: задача-владелец смёржена, тесты AC зелёные в CI сервиса. У критериев волны 6 в примечаниях указаны PR и sha мёрджа. У критериев волны 7 в примечаниях указаны PR, sha мёрджа и тесты из docs/status сервисов. Остальные строки `planned`: файла теста ещё нет. Идентификатор теста не совпадает с идентификатором задачи бэклога: `T-CORE-001` - задача, `T-CORE-001-01` - тест AC-CORE-001. Строки «изъят» в число AC не входят.

Уровни: `contract`, `integration`, `e2e-api`, `e2e-ui`, `load`, `docs-quality`. Стенды: `static`, `testcontainers`, `process`, `compose`, `k6`. Режимы LLM: `none`, `mock`, `bridge`, `real`.

## Матрица

### CORE

AC в модуле: 67.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-CORE-001 | Создание тенанта shop: ответ 201, в теле id и deploy_token_set=false, повтор того же имени даёт 409 CONFLICT | T-CORE-004 (#17) | integration | testcontainers | T-CORE-001-01 | tests/integration/core/test_ac_core_001.py | организация default без тенантов, имя shop | none | planned |
| AC-CORE-002 | GET /api/v1/tenants отдаёт shop и payments и не содержит ciphertext | T-CORE-004 (#17) | integration | testcontainers | T-CORE-002-01 | tests/integration/core/test_ac_core_002.py | два тенанта shop и payments, в базе есть ciphertext | none | planned |
| AC-CORE-003 | POST сервиса checkout возвращает 202, job в queued, в outbox есть событие job.init | T-CORE-005 (#21) | integration | testcontainers | T-CORE-003-01 | tests/integration/core/test_ac_core_003.py | тенант shop, repo_url https://github.com/example/checkout | none | passed |
| AC-CORE-004 | Без target_branch ветка пустая и source=default; с main source=explicit | T-CORE-005 (#21) | integration | testcontainers | T-CORE-004-01 | tests/integration/core/test_ac_core_004.py | два POST сервиса, одно тело без ветки и одно с main | none | passed |
| AC-CORE-005 | Deploy-токен пишется ciphertext с префиксом v1:, GET тенанта не показывает sample-token | T-CORE-003 (#18) | integration | testcontainers | T-CORE-005-01 | tests/integration/core/test_ac_core_005.py | deploy_token sample-token | none | planned |
| AC-CORE-006 | Повторный POST того же sha возвращает тот же job_id и idempotent_replay=true | T-CORE-014 (#42) | integration | testcontainers | T-CORE-006-01 | tests/integration/core/test_ac_core_006.py | sha уже лежит в job_commit | none | planned |
| AC-CORE-007 | Два sha с паузой меньше 30 с склеиваются в один update, head_sha равен второму | T-CORE-014 (#42) | integration | testcontainers | T-CORE-007-01 | tests/integration/core/test_ac_core_007.py | один сервис, два POST updates | none | planned |
| AC-CORE-008 | Новый sha при running update создаёт второй job в batching и не кладёт второй job.update в очередь | T-CORE-014 (#42) | integration | testcontainers | T-CORE-008-01 | tests/integration/core/test_ac_core_008.py | один update уже running | none | planned |
| AC-CORE-009 | Пороги diff: 524288 байт без полного реанализа, 524289 с ним, gzip 1048576 принят, 1048577 даёт 413 DIFF_TOO_LARGE | T-CORE-015 (#45) | integration | testcontainers | T-CORE-009-01 | tests/integration/core/test_ac_core_009.py | четыре тела updates на границе байт и gzip | none | planned |
| AC-CORE-010 | GET last-documented-sha отдаёт сохранённый sha; пустая ветка даёт 409 SERVICE_NOT_READY | T-CORE-013 (#41) | integration | testcontainers | T-CORE-010-01 | tests/integration/core/test_ac_core_010.py | sha 0123456789abcdef0123456789abcdef01234567, ветка main | none | planned |
| AC-CORE-011 | 100 POST updates за 60 с при остановленном analyzer: каждый ответ 202, p95 меньше 200 мс | T-CORE-013 (#41) | load | k6 | T-CORE-011-01 | tests/load/core/ac-core-011.js | сервис готов, ветка main, analyzer остановлен | none | planned |
| AC-CORE-012 | Паспорт отдаёт manual- и auto-ссылку, у manual source=manual, значений env нет | T-CORE-006 (#27) | integration | testcontainers | T-CORE-012-01 | tests/integration/core/test_ac_core_012.py | сервис с обоими типами ссылок | none | passed |
| AC-CORE-013 | GET раздела overview отдаёт текущее тело, список версий идёт от новой к старой | T-CORE-007 (#26) | integration | testcontainers | T-CORE-013-01 | tests/integration/core/test_ac_core_013.py | раздел overview и две версии | none | passed |
| AC-CORE-014 | HTTP и gRPC в обе стороны дают одну линию bidirectional, бейджи равны числу интеграций | T-CORE-008 (#31) | integration | testcontainers | T-CORE-014-01 | tests/integration/core/test_ac_core_014.py | пара сервисов с интеграциями в обе стороны | none | passed |
| AC-CORE-015 | Узел billing чужого тенанта входит в граф shop с foreign=true | T-CORE-008 (#31) | integration | testcontainers | T-CORE-015-01 | tests/integration/core/test_ac_core_015.py | query tenant_id=shop, узел billing в payments | none | passed |
| AC-CORE-016 | Поиск checkout возвращает первым exact и service_name checkout | T-CORE-016 (#53) | integration | testcontainers | T-CORE-016-01 | tests/integration/core/test_ac_core_016.py | алиас checkout и чанк с другим текстом | none | planned |
| AC-CORE-017 | SSE отдаёт text/event-stream, no-cache, X-Accel-Buffering no, retry 3000, кадр job.started и heartbeat без id не позже 16 с | T-CORE-017 (#51) | integration | testcontainers | T-CORE-017-01 | tests/integration/core/test_ac_core_017.py | строка outbox sse-события job.started | none | planned |
| AC-CORE-018 | Протухший Last-Event-ID даёт 409 EVENT_ID_EXPIRED и JSON, не поток | T-CORE-017 (#51) | integration | testcontainers | T-CORE-018-01 | tests/integration/core/test_ac_core_018.py | Last-Event-ID меньше минимального сохранённого sse id | none | planned |
| AC-CORE-019 | Retry failed job при attempt 4 ставит queued и attempt 5; при attempt 5 и у succeeded ответ 409 JOB_NOT_RETRYABLE | T-CORE-020 (#62) | integration | testcontainers | T-CORE-019-01 | tests/integration/core/test_ac_core_019.py | три job: failed/4, failed/5, succeeded | none | planned |
| AC-CORE-020 | Первый reanalyze возвращает 202, повтор при активном job даёт 409 CONFLICT | T-CORE-020 (#62) | integration | testcontainers | T-CORE-020-01 | tests/integration/core/test_ac_core_020.py | сервис без активного reanalyze, затем с ним | none | planned |
| AC-CORE-021 | Первый diagnose возвращает 202, повтор при активном job даёт 409 CONFLICT | T-CORE-020 (#62) | integration | testcontainers | T-CORE-021-01 | tests/integration/core/test_ac_core_021.py | сервис без активного diagnose, затем с ним | none | planned |
| AC-CORE-022 | DLQ retry возвращает сообщение в daas.jobs, discard ничего не публикует, повторный discard даёт 409 | T-CORE-021 (#63) | integration | testcontainers | T-CORE-022-01 | tests/integration/core/test_ac_core_022.py | две открытые строки DLQ | none | planned |
| AC-CORE-023 | Связь одной заглушки меняет только её интеграцию и удаляет только её | T-CORE-018 (#60) | integration | testcontainers | T-CORE-023-01 | tests/integration/core/test_ac_core_023.py | два stub, у каждого одна интеграция, и сервис-цель | none | planned |
| AC-CORE-024 | Удаление сервиса B даёт 404, у A цель становится заглушкой «не инициализирован» | T-CORE-019 (#61) | integration | testcontainers | T-CORE-024-01 | tests/integration/core/test_ac_core_024.py | сервис B, на который ссылается A | none | planned |
| AC-CORE-025 | job.resolve заменяет заглушку с отпечатком нового сервиса и пишет resolver.stub.replaced | T-CORE-018 (#60) | integration | testcontainers | T-CORE-025-01 | tests/integration/core/test_ac_core_025.py | stub с отпечатком, который появляется у сервиса после init | none | planned |
| AC-CORE-026 | В профиле test 91 день без коммитов даёт stale/no_commits, archived даёт stale/archived; вне test DAAS_CLOCK_NOW не читается | T-CORE-024 (#66) | integration | testcontainers | T-CORE-026-01 | tests/integration/core/test_ac_core_026.py | DAAS_PROFILE=test и отдельный прогон без профиля test | none | planned |
| AC-CORE-027 | Диспетчер публикует одну строку outbox в RabbitMQ и ставит state=published | T-CORE-011 (#22) | integration | testcontainers | T-CORE-027-01 | tests/integration/core/test_ac_core_027.py | outbox, вставленный analyzer в той же транзакции | none | passed |
| AC-CORE-028 | POST тенанта без имени даёт 400 VALIDATION_ERROR и details.field=name | T-CORE-010 (#15) | integration | testcontainers | T-CORE-028-01 | tests/integration/core/test_ac_core_028.py | тело без поля name | none | planned |
| AC-CORE-029 | Роль daas_analyzer не стирает manual-ссылку, UPDATE manual получает SQLSTATE 42501 | T-CORE-022 (#64) | integration | testcontainers | T-CORE-029-01 | tests/integration/core/test_ac_core_029.py | manual-ссылка и роль daas_analyzer | none | planned |
| AC-CORE-030 | В базе не больше одного update в queued, running или waiting_llm | T-CORE-014 (#42) | integration | testcontainers | T-CORE-030-01 | tests/integration/core/test_ac_core_030.py | один update уже running | none | planned |
| AC-CORE-031 | Страницы списка по 100 элементов не пересекаются, next_cursor равен id сотого | T-CORE-005 (#21) | integration | testcontainers | T-CORE-031-01 | tests/integration/core/test_ac_core_031.py | тенант с 250 сервисами с возрастающими id | none | passed |
| AC-CORE-032 | Cancel job в batching удаляет его job_commit; cancel running даёт 409 JOB_NOT_CANCELLABLE | T-CORE-020 (#62) | integration | testcontainers | T-CORE-032-01 | tests/integration/core/test_ac_core_032.py | job update в batching с двумя job_commit и отдельный running | none | planned |
| AC-CORE-033 | Свой алиас pay-api побеждает одноимённый чужой: цель checkout, не billing, узла ambiguous нет | T-CORE-018 (#60) | integration | testcontainers | T-CORE-033-01 | tests/integration/core/test_ac_core_033.py | alias-fixtures.md, shop/checkout и payments/billing с алиасом pay-api | none | planned |
| AC-CORE-034 | Алиас ledger в двух чужих тенантах даёт заглушку ambiguous, кандидаты billing и reporter, confidence не high | T-CORE-018 (#60) | integration | testcontainers | T-CORE-034-01 | tests/integration/core/test_ac_core_034.py | shop без алиаса ledger, payments/billing и audit/reporter | none | planned |
| AC-CORE-035 | Единственный чужой алиас fraud-api ведёт на billing без ambiguous | T-CORE-018 (#60) | integration | testcontainers | T-CORE-035-01 | tests/integration/core/test_ac_core_035.py | алиас fraud-api только у payments/billing | none | planned |
| AC-CORE-036 | Повтор алиаса pay-api в том же тенанте даёт 409 CONFLICT, в другом тенанте алиас разрешён | T-CORE-005 (#21) | integration | testcontainers | T-CORE-036-01 | tests/integration/core/test_ac_core_036.py | shop/checkout уже с pay-api, новый сервис в shop и в ops | none | passed |
| AC-CORE-037 | Один http_host в двух чужих тенантах даёт ambiguous; совпадение в своём тенанте снимает ambiguous | T-CORE-018 (#60) | integration | testcontainers | T-CORE-037-01 | tests/integration/core/test_ac_core_037.py | fingerprint http_host=shared:8080 | none | planned |
| AC-CORE-038 | Поиск stack=go и префикса селектора payments- возвращает только подходящий сервис, пустой результат даёт 200 | T-CORE-016 (#53) | integration | testcontainers | T-CORE-038-01 | tests/integration/core/test_ac_core_038.py | два сервиса на stack Go, селектор только у одного | none | planned |
| AC-CORE-039 | k6 50 VU 5 минут на каталоге 2000 сервисов: p95 списка, паспорта и search меньше 500 мс, графа меньше 2000 мс, не-2xx меньше 1% | T-CORE-016 (#53) | load | k6 | T-CORE-039-01 | tests/load/core/ac-core-039.js | daas-core/tests/load/seed.sql, seed 2000, 10 тенантов, 4000 рёбер | none | planned |
| AC-CORE-040 | PATCH заменяет manual-группы логов целиком, auto-группа остаётся, target_branch_source становится explicit | T-CORE-006 (#27) | integration | testcontainers | T-CORE-040-01 | tests/integration/core/test_ac_core_040.py | manual- и auto-группа, непустой target_branch | none | passed |
| AC-CORE-041 | clear_deploy_token снимает токен, DELETE тенанта даёт 204 и следующий GET 404 | T-CORE-004 (#17) | integration | testcontainers | T-CORE-041-01 | tests/integration/core/test_ac_core_041.py | тенант с deploy_token_set=true | none | planned |
| AC-CORE-042 | repo_url со схемой http, путь с .. и URL с /../ отклоняются 400 VALIDATION_ERROR | T-CORE-005 (#21) | integration | testcontainers | T-CORE-042-01 | tests/integration/core/test_ac_core_042.py | repo_url http://example.com/a, repo_path ../x, URL с /../ | none | passed |
| AC-CORE-043 | Повторный DELETE уже удалённого сервиса даёт 404 SERVICE_NOT_FOUND | T-CORE-005 (#21) | integration | testcontainers | T-CORE-043-01 | tests/integration/core/test_ac_core_043.py | сервис уже удалён | none | passed |
| AC-CORE-044 | Недоступный Postgres: GET /readyz возвращает 503 NOT_READY | T-CORE-010 (#15) | integration | testcontainers | T-CORE-044-01 | tests/integration/core/test_ac_core_044.py | остановленный Postgres | none | planned |
| AC-CORE-045 | Любой ответ core, включая 404, содержит заголовок X-Trace-Id в формате UUID | T-CORE-004 (#17) | integration | testcontainers | T-CORE-045-01 | tests/integration/core/test_ac_core_045.py | запрос заведомо отсутствующего ресурса и успешный ответ | none | planned |
| AC-CORE-046 | Поток SSE фильтруется по tenant_id; SweepPublishedOnce удаляет событие старше retention и не ждёт час | T-CORE-017 (#51) | integration | testcontainers | T-CORE-046-01 | tests/integration/core/test_ac_core_046.py | события двух тенантов и строка старше DAAS_SSE_RETENTION_HOURS | none | planned |
| AC-CORE-047 | Повторная доставка в q.dlq не создаёт вторую строку dlq_message, только consumer_inbox с тем же sha256 | T-CORE-011 (#22) | integration | testcontainers | T-CORE-047-01 | tests/integration/core/test_ac_core_047.py | один и тот же payload дважды | none | passed |
| AC-CORE-048 | Heartbeat старше 90 с при attempt 5 переводит job в failed с кодом JOB_STALE и routing_key dlq.job | T-CORE-024 (#66) | integration | testcontainers | T-CORE-048-01 | tests/integration/core/test_ac_core_048.py | job running, heartbeat старше 90 с, attempt 5 | none | planned |
| AC-CORE-049 | Impact глубины 3 по цепочке A-B-C-D возвращает B, C и D с distance 1, 2 и 3 | T-CORE-008 (#31) | integration | testcontainers | T-CORE-049-01 | tests/integration/core/test_ac_core_049.py | сервисы A, B, C, D и рёбра A-B, B-C, C-D | none | passed |
| AC-CORE-050 | При отсутствии exact первый элемент поиска имеет match_type=hybrid и score по RRF с k=60 | T-CORE-016 (#53) | integration | testcontainers | T-CORE-050-01 | tests/integration/core/test_ac_core_050.py | точка в Qdrant, exact-совпадения нет | none | planned |
| AC-CORE-051 | Git-credential расшифровывает текущим ключом и не переписывает ciphertext, пока ключ подходит | T-CORE-003 (#18) | integration | testcontainers | T-CORE-051-01 | tests/integration/core/test_ac_core_051.py | ciphertext текущим ключом, deploy_token_key_version=1, задан и предыдущий ключ | none | planned |
| AC-CORE-052 | В workflow CI daas-core есть lint, unit с порогом 80 процентов и сборка linux/amd64 и linux/arm64 | T-CORE-000 (#4) | contract | static | T-CORE-052-01 | tests/contract/core/test_ac_core_052.py | репозиторий daas-core, файл workflow | none | planned |
| AC-CORE-053 | Старт без DAAS_DATABASE_URL завершается кодом 1 и логом CONFIG_INVALID; с URL /healthz отдаёт 200 | T-CORE-001 (#10) | integration | testcontainers | T-CORE-053-01 | tests/integration/core/test_ac_core_053.py | процесс core, два прогона | none | planned |
| AC-CORE-054 | Текст миграции 000001_init.up.sql совпадает с postgres-ddl.sql без строк BEGIN и COMMIT | T-CORE-002 (#14) | contract | static | T-CORE-054-01 | tests/contract/core/test_ac_core_054.py | migrations/000001_init.up.sql и docs/data/postgres-ddl.sql | none | planned |
| AC-CORE-055 | Heartbeat старше 90 с при attempt 1 снова ставит job в queued, attempt 2, outbox на exchange daas.retry | T-CORE-024 (#66) | integration | testcontainers | T-CORE-055-01 | tests/integration/core/test_ac_core_055.py | job с протухшим heartbeat и attempt 1 | none | planned |
| AC-CORE-056 | 20-й коммит в той же транзакции переводит batching в queued, 21-й открывает новый job | T-CORE-015 (#45) | integration | testcontainers | T-CORE-056-01 | tests/integration/core/test_ac_core_056.py | 19 коммитов в одном batching, затем ещё два sha | none | planned |
| AC-CORE-057 | Поток коммитов дольше 120 с закрывает batching даже без тишины, если коммитов меньше 20 | T-CORE-015 (#45) | integration | testcontainers | T-CORE-057-01 | tests/integration/core/test_ac_core_057.py | коммиты каждую секунду, created_at первого старше 120 с | none | planned |
| AC-CORE-058 | POST updates с веткой develop при target_branch main даёт 409 BRANCH_MISMATCH и не создаёт job_commit | T-CORE-015 (#45) | integration | testcontainers | T-CORE-058-01 | tests/integration/core/test_ac_core_058.py | сервис с target_branch main | none | planned |
| AC-CORE-059 | 81 файл в updates включает полный реанализ; повтор того же sha после успеха идемпотентен | T-CORE-015 (#45) | integration | testcontainers | T-CORE-059-01 | tests/integration/core/test_ac_core_059.py | 81 файл ниже порога байт, затем повтор sha | none | planned |
| AC-CORE-060 | Внутренний git-credential отдаёт исходный токен и не пишет его в лог; через Nginx путь отвечает 404 | T-CORE-003 (#18) | integration | testcontainers | T-CORE-060-01 | tests/integration/core/test_ac_core_060.py | тенант с deploy-токеном, вызов с analyzer и снаружи на порту 8080 | none | planned |
| AC-CORE-061 | Ротация переписывает ciphertext новым ключом в той же транзакции; ключ, который не открывает токен, даёт 500 TOKEN_DECRYPT_FAILED и не меняет колонки | T-CORE-003 (#18) | integration | testcontainers | T-CORE-061-01 | tests/integration/core/test_ac_core_061.py | прежний ключ в DAAS_TOKEN_ENCRYPTION_KEY_PREVIOUS, version остаётся 1 | none | planned |
| AC-CORE-062 | Шаг с одной БД checkout создаёт узел database с label checkout db и ребро kind=db без target_service_id | T-AN-010 (#33) | integration | testcontainers | T-CORE-062-01 | tests/integration/core/test_ac_core_062.py | ответ integrations с одной базой имени checkout | none | planned |
| AC-CORE-063 | Второй POST того же окна заменяет diff_gzip и статус файла; превышение порога файлов обнуляет diff_gzip | T-CORE-014 (#42) | integration | testcontainers | T-CORE-063-01 | tests/integration/core/test_ac_core_063.py | batching job с README.md modified, второй gzip со status deleted | none | planned |
| AC-CORE-064 | Ребро брокера идёт от producer inventory к consumer billing; два consumer дают два ребра без ambiguous | T-CORE-018 (#60) | integration | testcontainers | T-CORE-064-01 | tests/integration/core/test_ac_core_064.py | broker direction out и in, fingerprint stock.reserved | none | planned |
| AC-CORE-065 | Если inventory инициализирован раньше billing, ResolveJob billing снимает заглушку topic:stock.reserved и не дублирует ребро | T-CORE-018 (#60) | integration | testcontainers | T-CORE-065-01 | tests/integration/core/test_ac_core_065.py | init inventory раньше billing, stub topic:stock.reserved | none | planned |
| AC-CORE-066 | Если billing инициализирован раньше inventory, ResolveJob inventory строит одно ребро producer к consumer | T-CORE-018 (#60) | integration | testcontainers | T-CORE-066-01 | tests/integration/core/test_ac_core_066.py | consumer stock.reserved protocol rabbitmq уже есть, заглушки ещё нет | none | planned |
| AC-CORE-067 | Второй consumer того же топика добавляет второе ребро и не дублирует ребро на первого | T-CORE-018 (#60) | integration | testcontainers | T-CORE-067-01 | tests/integration/core/test_ac_core_067.py | producer inventory и consumer billing уже связаны, заглушка снята | none | planned |

### ANALYZER

AC в модуле: 50.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-ANALYZER-001 | Повтор init после падения на шаге api не вызывает LLM для project_map и modules | T-AN-006 (#24) | integration | testcontainers | T-ANALYZER-001-01 | tests/integration/analyzer/test_ac_analyzer_001.py | init упал после успешного шага modules, то же сообщение снова | mock | passed |
| AC-ANALYZER-002 | Повтор шага modules с тем же input_hash не обращается к клиенту LLM | T-AN-006 (#24) | integration | testcontainers | T-ANALYZER-002-01 | tests/integration/analyzer/test_ac_analyzer_002.py | job_step modules уже succeeded | mock | passed |
| AC-ANALYZER-003 | Go-маршрут получает code_path из tree-sitter, файл example.rs уходит в LLM как unparsed | T-AN-005 (#23), T-AN-009 (#30) | integration | testcontainers | T-ANALYZER-003-01 | tests/integration/analyzer/test_ac_analyzer_003.py | репозиторий на Go и файл example.rs | mock | passed |
| AC-ANALYZER-004 | Доля кириллицы 0.2 при 20 буквах даёт RUSSIAN_RATIO; 19 букв проверку пропускают; доля 0.5 пишет раздел | T-AN-011 (#34) | integration | testcontainers | T-ANALYZER-004-01 | tests/integration/analyzer/test_ac_analyzer_004.py | три ответа documentation: 20 букв и 0.2, 19 букв и 0.2, 20 букв и 0.5 | mock | planned |
| AC-ANALYZER-005 | Ссылка на файл, которого нет в клоне, даёт SOURCE_REF_MISSING и откатывает транзакцию документации | T-AN-011 (#34) | integration | testcontainers | T-ANALYZER-005-01 | tests/integration/analyzer/test_ac_analyzer_005.py | source_ref на missing.go | mock | planned |
| AC-ANALYZER-006 | На миллионе токенов следующий вызов не стартует: TOKEN_BUDGET_EXCEEDED, последний успешный шаг сохранён | T-AN-011 (#34) | integration | testcontainers | T-ANALYZER-006-01 | tests/integration/analyzer/test_ac_analyzer_006.py | сумма токенов шагов 1000000 | mock | planned |
| AC-ANALYZER-007 | Четыре ответа 429 роли ANALYSIS и затем валидный FALLBACK завершают шаг, в журнале 4 и 1 вызов | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-007-01 | tests/integration/analyzer/test_ac_analyzer_007.py | скрипт мока: 4 раза 429 на project_map, затем FALLBACK | mock | planned |
| AC-ANALYZER-008 | Ответ 401 даёт LLM_AUTH и не вызывает роль FALLBACK | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-008-01 | tests/integration/analyzer/test_ac_analyzer_008.py | скрипт мока, роль ANALYSIS, ошибка 401 | mock | planned |
| AC-ANALYZER-009 | Triage cosmetic не меняет текст разделов, сдвигает last_documented_sha и не пишет job.index | T-AN-014 (#44) | integration | testcontainers | T-ANALYZER-009-01 | tests/integration/analyzer/test_ac_analyzer_009.py | ответ triage class cosmetic | mock | planned |
| AC-ANALYZER-010 | force_full_reanalysis пропускает triage и выполняет шесть шагов init | T-AN-015 (#46) | integration | testcontainers | T-ANALYZER-010-01 | tests/integration/analyzer/test_ac_analyzer_010.py | job update с force_full_reanalysis=true | mock | planned |
| AC-ANALYZER-011 | Успешный minimal-edit пишет новую версию раздела, index и sse в одной транзакции и не трогает соседний раздел | T-AN-015 (#46) | integration | testcontainers | T-ANALYZER-011-01 | tests/integration/analyzer/test_ac_analyzer_011.py | local-правка одного раздела, прошедшая валидацию | mock | planned |
| AC-ANALYZER-012 | Индексатор обновляет в Qdrant только чанк с новым content_hash | T-AN-016 (#47) | integration | testcontainers | T-ANALYZER-012-01 | tests/integration/analyzer/test_ac_analyzer_012.py | два чанка, изменился один | mock | planned |
| AC-ANALYZER-013 | UUID чанка стабилен для service_id, section_id и ordinal и не зависит от текста | T-AN-012 (#37) | integration | testcontainers | T-ANALYZER-013-01 | tests/integration/analyzer/test_ac_analyzer_013.py | один и тот же ключ, два расчёта | mock | planned |
| AC-ANALYZER-014 | Совпавший count переключает алиас docs_active; расхождение оставляет старый алиас и даёт INDEX_COUNT_MISMATCH | T-AN-017 (#54) | integration | testcontainers | T-ANALYZER-014-01 | tests/integration/analyzer/test_ac_analyzer_014.py | полная переиндексация, две сверки count | mock | planned |
| AC-ANALYZER-015 | Запись вектора bge_m3 в коллекцию с другим источником даёт EMBEDDING_SOURCE_MISMATCH и не добавляет точек | T-AN-017 (#54) | integration | testcontainers | T-ANALYZER-015-01 | tests/integration/analyzer/test_ac_analyzer_015.py | алиас смотрит на коллекцию det_v1 | mock | planned |
| AC-ANALYZER-016 | Deterministic-вектор фразы checkout у мока и analyzer совпадает поэлементно, длина 1024 | T-AN-003 (#16) | integration | testcontainers | T-ANALYZER-016-01 | tests/integration/analyzer/test_ac_analyzer_016.py | текст checkout, режим deterministic | mock | planned |
| AC-ANALYZER-017 | В режиме bridge сообщение RabbitMQ уже подтверждено, когда job в waiting_llm, а шаг ещё не succeeded | T-AN-013 (#38) | e2e-api | compose | T-ANALYZER-017-01 | tests/e2e/api/analyzer/test_ac_analyzer_017.py | DAAS_LLM_PROVIDER=bridge | bridge | planned |
| AC-ANALYZER-018 | Отдельный прогон reaper не делается: поведение закрывает AC-CORE-055, analyzer не содержит reaper и не пишет heartbeat вне running и waiting_llm | T-AN-013 (#38) | integration | testcontainers | T-ANALYZER-018-01 | tests/integration/analyzer/test_ac_analyzer_018.py | код analyzer, пара к тесту AC-CORE-055 | none | planned |
| AC-ANALYZER-019 | Диагност сохраняет diagnose_report из примера и не меняет body_md разделов | T-AN-019 (#67) | integration | testcontainers | T-ANALYZER-019-01 | tests/integration/analyzer/test_ac_analyzer_019.py | JSON примера docs/contracts/llm/examples/diagnostic.json | mock | planned |
| AC-ANALYZER-020 | archived=true берётся только с фикстурного GitHub URL; ответ 403 не роняет init; file:// читает daas-meta.json | T-AN-004 (#20) | integration | testcontainers | T-ANALYZER-020-01 | tests/integration/analyzer/test_ac_analyzer_020.py | example/archived-demo, локальный DAAS_GITHUB_API_URL, демо file:// | none | planned |
| AC-ANALYZER-021 | Ключ с пробелами и лишним Bearer уходит в заголовок одним Bearer sample-key | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-021-01 | tests/integration/analyzer/test_ac_analyzer_021.py | env со значением Bearer sample-key и пробелами по краям | none | planned |
| AC-ANALYZER-022 | Постоянная ошибка схемы на minimal-edit не сдвигает sha, не растит attempt и кладёт конверт в DLQ | T-AN-015 (#46) | integration | testcontainers | T-ANALYZER-022-01 | tests/integration/analyzer/test_ac_analyzer_022.py | triage уже прошёл, minimal-edit получает LLM_SCHEMA | mock | planned |
| AC-ANALYZER-023 | Отсутствующий каталог file:///demo/missing завершает job кодом GIT_CLONE, attempt не растёт | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-023-01 | tests/integration/analyzer/test_ac_analyzer_023.py | repo_url file:///demo/missing | none | planned |
| AC-ANALYZER-024 | Отсутствие целевой ветки в ls-remote даёт GIT_BRANCH_NOT_FOUND и не пишет last_commit_at | T-AN-004 (#20) | integration | testcontainers | T-ANALYZER-024-01 | tests/integration/analyzer/test_ac_analyzer_024.py | ls-remote без нужной ветки | none | planned |
| AC-ANALYZER-025 | Git со stderr Authentication failed и кодом 128 даёт GIT_AUTH, attempt не растёт | T-AN-004 (#20) | integration | testcontainers | T-ANALYZER-025-01 | tests/integration/analyzer/test_ac_analyzer_025.py | testdata/git-reject-auth в PATH | none | planned |
| AC-ANALYZER-026 | Пустая ветка со source=default берёт main из HEAD и не меняет source | T-AN-004 (#20) | integration | testcontainers | T-ANALYZER-026-01 | tests/integration/analyzer/test_ac_analyzer_026.py | target_branch пустой, ls-remote HEAD указывает на main | none | planned |
| AC-ANALYZER-027 | Оценка ceil(символы/4) выше потолка шага даёт STEP_TOKEN_CEILING, предыдущий успешный шаг остаётся | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-027-01 | tests/integration/analyzer/test_ac_analyzer_027.py | потолок project_map 80000, 320004 символа без usage | mock | planned |
| AC-ANALYZER-028 | Triage structural вызывает шаг integrations и minimal-edit перечисленных разделов | T-AN-010 (#33) | integration | testcontainers | T-ANALYZER-028-01 | tests/integration/analyzer/test_ac_analyzer_028.py | ответ triage class=structural | mock | planned |
| AC-ANALYZER-029 | Невалидный end_line и body_md длиннее 20000 не коммитятся; длина 20000 при верных строках коммитится | T-AN-011 (#34) | integration | testcontainers | T-ANALYZER-029-01 | tests/integration/analyzer/test_ac_analyzer_029.py | три ответа minimal-edit | mock | planned |
| AC-ANALYZER-030 | Три ответа embeddings 500 без режима deterministic дают EMBEDDING_FAILED | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-030-01 | tests/integration/analyzer/test_ac_analyzer_030.py | embeddings три раза отвечают 500 | mock | planned |
| AC-ANALYZER-031 | Вектор из 1023 чисел даёт EMBEDDING_DIM_MISMATCH, точка не пишется | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-031-01 | tests/integration/analyzer/test_ac_analyzer_031.py | ответ embeddings длины 1023 | mock | planned |
| AC-ANALYZER-032 | Смена алиаса коллекции в середине full_rebuild даёт INDEX_ALIAS_MOVED | T-AN-012 (#37) | integration | testcontainers | T-ANALYZER-032-01 | tests/integration/analyzer/test_ac_analyzer_032.py | алиас сменился во время сверки | none | planned |
| AC-ANALYZER-033 | Старт без таблицы schema_migrations завершается ненулевым кодом и логом MIGRATIONS_MISSING | T-AN-001 (#11) | integration | testcontainers | T-ANALYZER-033-01 | tests/integration/analyzer/test_ac_analyzer_033.py | пустая база без schema_migrations | none | planned |
| AC-ANALYZER-034 | Без usage 40 символов записываются как 10 токенов и usage_estimated=true | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-034-01 | tests/integration/analyzer/test_ac_analyzer_034.py | промпт и ответ вместе 40 символов | mock | planned |
| AC-ANALYZER-035 | Реанализ удаляет раздел, которого нет в новом наборе, вместе с его чанками | T-AN-011 (#34) | integration | testcontainers | T-ANALYZER-035-01 | tests/integration/analyzer/test_ac_analyzer_035.py | набор разделов без прежнего slug old, source=reanalyze | mock | planned |
| AC-ANALYZER-036 | При лимите двух одновременных вызовов третий не уходит в мок, и это не ответ 429 наружу | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-036-01 | tests/integration/analyzer/test_ac_analyzer_036.py | DAAS_LLM_MAX_CONCURRENCY=2, мок считает параллельные запросы | mock | planned |
| AC-ANALYZER-037 | Пустые description и stack заполняются из успешного ответа project_map | T-AN-007 (#25) | integration | testcontainers | T-ANALYZER-037-01 | tests/integration/analyzer/test_ac_analyzer_037.py | пустой паспорт и ответ project_map | mock | passed |
| AC-ANALYZER-038 | После рестарта шаг modules с тем же input_hash снова не вызывает LLM | T-AN-008 (#29) | integration | testcontainers | T-ANALYZER-038-01 | tests/integration/analyzer/test_ac_analyzer_038.py | сохранённый JSON modules по схеме | mock | passed |
| AC-ANALYZER-040 | Успешный шаг integrations записывает строку http и её fingerprint | T-AN-010 (#33) | integration | testcontainers | T-ANALYZER-040-01 | tests/integration/analyzer/test_ac_analyzer_040.py | ответ integrations с одним http | mock | planned |
| AC-ANALYZER-041 | Блок mermaid с синтаксической ошибкой сохраняется в body_md, job из-за mermaid не падает | T-AN-010 (#33) | integration | testcontainers | T-ANALYZER-041-01 | tests/integration/analyzer/test_ac_analyzer_041.py | раздел documentation с битым блоком mermaid | mock | planned |
| AC-ANALYZER-042 | В workflow CI analyzer есть lint, unit с порогом 80 процентов и образ linux/amd64 и linux/arm64 | T-AN-000 (#5) | contract | static | T-ANALYZER-042-01 | tests/contract/analyzer/test_ac_analyzer_042.py | репозиторий daas-analyzer, файл workflow | none | planned |
| AC-ANALYZER-043 | Старт без DAAS_ANALYZER_DATABASE_URL завершается кодом 1 и логом CONFIG_INVALID | T-AN-001 (#11) | integration | testcontainers | T-ANALYZER-043-01 | tests/integration/analyzer/test_ac_analyzer_043.py | процесс analyzer без переменной | none | planned |
| AC-ANALYZER-044 | В профиле test часы на 91 день позже коммита: analyzer сам ставит stale и no_commits ещё до reaper | T-AN-021 (#65) | integration | testcontainers | T-ANALYZER-044-01 | tests/integration/analyzer/test_ac_analyzer_044.py | DAAS_PROFILE=test, DAAS_CLOCK_NOW на 91 день позже last_commit_at | none | planned |
| AC-ANALYZER-046 | Фикстура inventory записывает топик stock.reserved как kind=broker и broker_protocol=rabbitmq | T-AN-010 (#33) | integration | testcontainers | T-ANALYZER-046-01 | tests/integration/analyzer/test_ac_analyzer_046.py | mocks/llm-mock/fixtures/inventory/integrations.json | mock | planned |
| AC-ANALYZER-047 | GIT_ASKPASS печатает токен core, ключа шифрования в окружении нет; без токена clone идёт без кредов | T-AN-004 (#20) | integration | testcontainers | T-ANALYZER-047-01 | tests/integration/analyzer/test_ac_analyzer_047.py | внутренний GET core с token sample-token и вариант token null | none | planned |
| AC-ANALYZER-048 | Обрыв git по таймауту при attempt 1 возвращает job в очередь через daas.retry; GIT_AUTH сразу падает в DLQ | T-AN-013 (#38) | integration | testcontainers | T-ANALYZER-048-01 | tests/integration/analyzer/test_ac_analyzer_048.py | сообщение уже ack, attempt 1 | mock | planned |
| AC-ANALYZER-049 | Повтор integrations удаляет узел old db, оставляет checkout db и перевязывает ребро базы | T-AN-015 (#46) | integration | testcontainers | T-ANALYZER-049-01 | tests/integration/analyzer/test_ac_analyzer_049.py | graph_node old db и checkout db, ответ только с БД checkout | mock | planned |
| AC-ANALYZER-050 | Вектор длины 768 после ack даёт failed EMBEDDING_DIM_MISMATCH без роста attempt; исключение без кода уходит в retry UNHANDLED | T-AN-013 (#38) | integration | testcontainers | T-ANALYZER-050-01 | tests/integration/analyzer/test_ac_analyzer_050.py | эмбеддинг длины 768 и отдельное исключение, attempt 1 | mock | planned |
| AC-ANALYZER-051 | Ответ core 500 TOKEN_DECRYPT_FAILED не начинает clone и не берёт env-токен; ответ 404 сразу failed | T-AN-013 (#38) | integration | testcontainers | T-ANALYZER-051-01 | tests/integration/analyzer/test_ac_analyzer_051.py | тенант с токеном, DAAS_GIT_DEPLOY_TOKEN тоже задан | none | planned |
| AC-ANALYZER-052 | Четыре невалидных ответа ANALYSIS и четыре FALLBACK роняют шаг кодом LLM_SCHEMA | T-AN-002 (#19) | integration | testcontainers | T-ANALYZER-052-01 | tests/integration/analyzer/test_ac_analyzer_052.py | скрипт мока, 4 плюс 4 элемента schema_fail одной схемы | mock | planned |

### FRONTEND

AC в модуле: 34.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-FRONTEND-001 | Селектор тенанта показывает оба имени и пишет выбранный id в localStorage daas.tenantId | T-FE-002 (#28) | e2e-ui | compose | T-FRONTEND-001-01 | tests/e2e/ui/frontend/ac-frontend-001.spec.ts | API с двумя тенантами | mock | passed |
| AC-FRONTEND-002 | Форма тенанта шлёт POST /api/v1/tenants и после успеха не оставляет пароль токена в DOM | T-FE-002 (#28) | e2e-ui | compose | T-FRONTEND-002-01 | tests/e2e/ui/frontend/ac-frontend-002.spec.ts | форма создания тенанта | mock | passed |
| AC-FRONTEND-003 | Форма сервиса шлёт target_branch, links и log_groups, пустая ветка уходит пустой строкой | T-FE-003 (#32) | e2e-ui | compose | T-FRONTEND-003-01 | tests/e2e/ui/frontend/ac-frontend-003.spec.ts | форма сервиса с веткой, ссылкой и группой логов | mock | passed |
| AC-FRONTEND-004 | Граф на 20 узлов вызывает ELK один раз; фикстура 500 узлов укладывается в пороги отрисовки и long task | T-FE-004 (#35) | e2e-ui | compose | T-FRONTEND-004-01, T-FRONTEND-004-02 | tests/e2e/ui/frontend/ac-frontend-004.spec.ts, tests/e2e/ui/frontend/ac-frontend-004-layout.ts | ответ графа на 20 узлов и daas-frontend/src/graph/fixtures/graph-500.json, viewport 1280 на 720 | mock | planned |
| AC-FRONTEND-005 | Узел базы целиком лежит внутри bounding box своего сервиса | T-FE-004 (#35) | e2e-ui | compose | T-FRONTEND-005-01 | tests/e2e/ui/frontend/ac-frontend-005.spec.ts | узел database с parent_id сервиса, Playwright boundingBox | mock | planned |
| AC-FRONTEND-006 | Заглушка рисуется пунктирной рамкой и текстом «не инициализирован» | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-006-01 | tests/e2e/ui/frontend/ac-frontend-006.spec.ts | узел kind stub | mock | planned |
| AC-FRONTEND-007 | Ребро assumed пунктирное с текстом «требует проверки», confirmed сплошное | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-007-01 | tests/e2e/ui/frontend/ac-frontend-007.spec.ts | два ребра, ui_state assumed и confirmed | mock | planned |
| AC-FRONTEND-008 | На линии ребра видны счётчики HTTP и gRPC | T-FE-004 (#35) | e2e-ui | compose | T-FRONTEND-008-01 | tests/e2e/ui/frontend/ac-frontend-008.spec.ts | badge http=7 и grpc=3 | mock | planned |
| AC-FRONTEND-009 | Клик по ребру показывает тип, синхронность, направление, метод, эндпоинт, описание, уверенность и ссылки | T-FE-009 (#59) | e2e-ui | compose | T-FRONTEND-009-01 | tests/e2e/ui/frontend/ac-frontend-009.spec.ts | ребро с заполненными полями интеграции | mock | planned |
| AC-FRONTEND-010 | Панель сервиса содержит табы Обзор, Документация, API, Интеграции, Данные, Ссылки и История | T-FE-006 (#39) | e2e-ui | compose | T-FRONTEND-010-01 | tests/e2e/ui/frontend/ac-frontend-010.spec.ts | клик по узлу сервиса | mock | planned |
| AC-FRONTEND-011 | Markdown показывает заголовок-якорь, таблицу, callout NOTE и блок кода | T-FE-006 (#39) | e2e-ui | compose | T-FRONTEND-011-01 | tests/e2e/ui/frontend/ac-frontend-011.spec.ts | раздел с заголовком, таблицей, цитатой NOTE и кодом | mock | planned |
| AC-FRONTEND-012 | Битый mermaid не роняет панель: видны исходный блок, текст ошибки parse и абзац после него | T-FE-008 (#40) | e2e-ui | compose | T-FRONTEND-012-01 | tests/e2e/ui/frontend/ac-frontend-012.spec.ts | раздел с ошибочным блоком mermaid и абзацем следом | mock | planned |
| AC-FRONTEND-013 | Чужой узел billing получает класс foreign-tenant и имя своего тенанта | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-013-01 | tests/e2e/ui/frontend/ac-frontend-013.spec.ts | выбран shop, узел billing из payments | mock | planned |
| AC-FRONTEND-014 | Узел stale имеет opacity 0.45 и предупреждение на графе и в панели | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-014-01 | tests/e2e/ui/frontend/ac-frontend-014.spec.ts | узел stale=true | mock | planned |
| AC-FRONTEND-015 | История раздела группируется по sha, новая группа сверху | T-FE-007 (#78) | e2e-ui | compose | T-FRONTEND-015-01 | tests/e2e/ui/frontend/ac-frontend-015.spec.ts | две версии раздела с разными sha | mock | planned |
| AC-FRONTEND-016 | У карточки failed есть кнопка retry, у succeeded её нет | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-016-01 | tests/e2e/ui/frontend/ac-frontend-016.spec.ts | job failed и job succeeded | mock | planned |
| AC-FRONTEND-017 | Кнопка discard открытой строки DLQ шлёт POST discard | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-017-01 | tests/e2e/ui/frontend/ac-frontend-017.spec.ts | открытая строка DLQ в админке | mock | planned |
| AC-FRONTEND-018 | Связывание заглушки шлёт POST /api/v1/ops/stubs/{id}/link с service_id | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-018-01 | tests/e2e/ui/frontend/ac-frontend-018.spec.ts | список заглушек и выбранный сервис | mock | planned |
| AC-FRONTEND-019 | Сохранение manual-ссылок шлёт PATCH с links и без body_md | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-019-01 | tests/e2e/ui/frontend/ac-frontend-019.spec.ts | форма правки сервиса | mock | planned |
| AC-FRONTEND-020 | SSE job.succeeded, graph.changed или resolver.stub.replaced повторяет GET graph не позже 2 с без полной перезагрузки | T-FE-010 (#52) | e2e-ui | compose | T-FRONTEND-020-01 | tests/e2e/ui/frontend/ac-frontend-020.spec.ts | открытый граф и три вида событий | mock | planned |
| AC-FRONTEND-021 | Вне админки на экране документации нет поля редактирования markdown | T-FE-006 (#39) | e2e-ui | compose | T-FRONTEND-021-01 | tests/e2e/ui/frontend/ac-frontend-021.spec.ts | экран графа | mock | planned |
| AC-FRONTEND-022 | Неоднозначная заглушка показывает текст «неоднозначно» и обоих кандидатов и не выбирает цель ребра | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-022-01 | tests/e2e/ui/frontend/ac-frontend-022.spec.ts | stub ambiguous, кандидаты billing/payments и reporter/audit | mock | planned |
| AC-FRONTEND-023 | На экране поиска exact стоит выше hybrid, клик по строке открывает сервис на графе | T-FE-012 (#58) | e2e-ui | compose | T-FRONTEND-023-01 | tests/e2e/ui/frontend/ac-frontend-023.spec.ts | выдача с exact и hybrid | mock | planned |
| AC-FRONTEND-024 | Ошибка 409 CONFLICT показывается текстом error.message под полем имени | T-FE-002 (#28) | e2e-ui | compose | T-FRONTEND-024-01 | tests/e2e/ui/frontend/ac-frontend-024.spec.ts | ответ API 409 на имя тенанта | mock | passed |
| AC-FRONTEND-025 | Экран тенанта шлёт PATCH с новым токеном, PATCH с clear_deploy_token и DELETE | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-025-01 | tests/e2e/ui/frontend/ac-frontend-025.spec.ts | маршрут /admin/tenants/:id | mock | planned |
| AC-FRONTEND-026 | Первый клик удаления сервиса не шлёт DELETE, второй клик не позже 5 с шлёт | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-026-01 | tests/e2e/ui/frontend/ac-frontend-026.spec.ts | карточка сервиса в админке | mock | planned |
| AC-FRONTEND-027 | У batching виден cancel и скрыт retry, у running cancel скрыт, у failed видны retry, reanalyze и diagnose | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-027-01 | tests/e2e/ui/frontend/ac-frontend-027.spec.ts | три карточки job | mock | planned |
| AC-FRONTEND-028 | После job.failed виден прежний sha либо текст «документация ещё не построена», если sha ещё null | T-FE-011 (#68) | e2e-ui | compose | T-FRONTEND-028-01 | tests/e2e/ui/frontend/ac-frontend-028.spec.ts | SSE job.failed, sha 0123456789abcdef0123456789abcdef01234567 и вариант null | mock | planned |
| AC-FRONTEND-029 | Ответ 409 EVENT_ID_EXPIRED заново запрашивает граф и открывает EventSource без протухшего Last-Event-ID | T-FE-006 (#39) | e2e-ui | compose | T-FRONTEND-029-01 | tests/e2e/ui/frontend/ac-frontend-029.spec.ts | протухший Last-Event-ID | mock | planned |
| AC-FRONTEND-030 | У ребра bidirectional на линии две стрелки | T-FE-004 (#35) | e2e-ui | compose | T-FRONTEND-030-01 | tests/e2e/ui/frontend/ac-frontend-030.spec.ts | ребро bidirectional=true | mock | planned |
| AC-FRONTEND-031 | Ссылка с source=manual показывает бейдж «вручную» | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-031-01 | tests/e2e/ui/frontend/ac-frontend-031.spec.ts | таб Ссылки | mock | planned |
| AC-FRONTEND-033 | Клик по ссылке #overview прокручивает к якорю этого slug | T-FE-005 (#36) | e2e-ui | compose | T-FRONTEND-033-01 | tests/e2e/ui/frontend/ac-frontend-033.spec.ts | markdown со ссылкой #overview | mock | planned |
| AC-FRONTEND-034 | В workflow CI frontend есть lint, unit и образ linux/amd64 и linux/arm64 | T-FE-000 (#6) | contract | static | T-FRONTEND-034-01 | tests/contract/frontend/test_ac_frontend_034.py | репозиторий daas-frontend, файл workflow | none | planned |
| AC-FRONTEND-035 | Маршрут / отвечает 200 и не пишет необработанное исключение на пустом графе | T-FE-001 (#12) | e2e-ui | compose | T-FRONTEND-035-01 | tests/e2e/ui/frontend/ac-frontend-035.spec.ts | собранный каркас, пустой граф | mock | planned |

### CIRUNNER

AC в модуле: 12.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-CIRUNNER-001 | Команда update на ветке main сначала читает сервис, затем last-documented-sha и ожидает заданный sha | T-CI-002 (#48) | integration | process | T-CIRUNNER-001-01 | tests/integration/ci-runner/test_ac_ci_runner_001.py | ответ core: ветка main и sha 0123456789abcdef0123456789abcdef01234567 | none | planned |
| AC-CIRUNNER-002 | Тело update содержит status=modified и непустой diff_gzip_base64, core отвечает 202 | T-CI-002 (#48) | integration | process | T-CIRUNNER-002-01 | tests/integration/ci-runner/test_ac_ci_runner_002.py | diff одного изменённого файла | none | planned |
| AC-CIRUNNER-003 | Текущая ветка develop при цели main не выполняет POST и завершается кодом 0 | T-CI-002 (#48) | integration | process | T-CIRUNNER-003-01 | tests/integration/ci-runner/test_ac_ci_runner_003.py | git-ветка develop, target_branch main | none | planned |
| AC-CIRUNNER-004 | В examples/gitlab-ci.yml у job docs стоят allow_failure true и правило только на DAAS_TARGET_BRANCH | T-CI-003 (#49) | contract | static | T-CIRUNNER-004-01 | tests/contract/ci-runner/test_ac_ci_runner_004.py | файл examples/gitlab-ci.yml | none | planned |
| AC-CIRUNNER-005 | Если core не слушает порт, команда update завершается кодом 4 | T-CI-002 (#48) | integration | process | T-CIRUNNER-005-01 | tests/integration/ci-runner/test_ac_ci_runner_005.py | закрытый порт core | none | planned |
| AC-CIRUNNER-006 | Посторонний токен из окружения не попадает в stdout, заголовок Authorization не логируется | T-CI-002 (#48) | integration | process | T-CIRUNNER-006-01 | tests/integration/ci-runner/test_ac_ci_runner_006.py | токен только в окружении процесса | none | planned |
| AC-CIRUNNER-007 | Несовпадение DAAS_TARGET_BRANCH и ветки сервиса даёт код 2, лог BRANCH_MISMATCH и не выполняет POST | T-CI-001 (#43) | integration | process | T-CIRUNNER-007-01 | tests/integration/ci-runner/test_ac_ci_runner_007.py | DAAS_TARGET_BRANCH=develop, сервис на main | none | planned |
| AC-CIRUNNER-008 | Ответ last-documented-sha 409 SERVICE_NOT_READY даёт код выхода 3 | T-CI-001 (#43) | integration | process | T-CIRUNNER-008-01 | tests/integration/ci-runner/test_ac_ci_runner_008.py | core отвечает 409 SERVICE_NOT_READY | none | planned |
| AC-CIRUNNER-009 | Пока documented sha ещё null, поля diff_gzip_base64 в теле нет | T-CI-001 (#43) | integration | process | T-CIRUNNER-009-01 | tests/integration/ci-runner/test_ac_ci_runner_009.py | ответ last-documented-sha с пустым sha | none | planned |
| AC-CIRUNNER-010 | Статусы git A, M, D и R становятся added, modified, deleted и renamed | T-CI-001 (#43) | integration | process | T-CIRUNNER-010-01 | tests/integration/ci-runner/test_ac_ci_runner_010.py | git diff --name-status с четырьмя статусами | none | planned |
| AC-CIRUNNER-011 | В examples/github-actions.yml есть daas-ci-runner update и push в ветку из vars.DAAS_TARGET_BRANCH | T-CI-001 (#43) | contract | static | T-CIRUNNER-011-01 | tests/contract/ci-runner/test_ac_ci_runner_011.py | файл examples/github-actions.yml | none | planned |
| AC-CIRUNNER-012 | В workflow CI daas-ci-runner есть job lint, job unit с порогом 80% statements пакетов internal и job сборки образа linux/amd64 и linux/arm64 | T-CI-000 (#7) | contract | static | T-CIRUNNER-012-01 | tests/contract/ci-runner/test_ac_ci_runner_012.py | репозиторий daas-ci-runner, каталог .github/workflows | none | planned |

### MCP

AC в модуле: 11.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-MCP-001 | Клиент без заголовка Authorization открывает Streamable HTTP /mcp и получает ровно семь инструментов | T-MCP-001 (#55) | integration | compose | T-MCP-001-01 | tests/integration/mcp/test_ac_mcp_001.py | процесс MCP, официальный SDK | none | planned |
| AC-MCP-002 | search_docs возвращает match_type exact и тот же service_id, что отдал core | T-MCP-002 (#56) | integration | compose | T-MCP-002-01 | tests/integration/mcp/test_ac_mcp_002.py | ответ core search с exact-попаданием | none | planned |
| AC-MCP-003 | get_service совпадает с GET паспорта | T-MCP-002 (#56) | integration | compose | T-MCP-003-01 | tests/integration/mcp/test_ac_mcp_003.py | паспорт сервиса в core | none | planned |
| AC-MCP-004 | get_section отдаёт тот же body_md, что GET раздела overview | T-MCP-002 (#56) | integration | compose | T-MCP-004-01 | tests/integration/mcp/test_ac_mcp_004.py | раздел overview | none | planned |
| AC-MCP-005 | Число элементов get_api совпадает с GET api-operations | T-MCP-003 (#57) | integration | compose | T-MCP-005-01 | tests/integration/mcp/test_ac_mcp_005.py | список операций сервиса | none | planned |
| AC-MCP-006 | get_dependencies совпадает с GET integrations | T-MCP-003 (#57) | integration | compose | T-MCP-006-01 | tests/integration/mcp/test_ac_mcp_006.py | интеграции сервиса | none | planned |
| AC-MCP-007 | get_graph совпадает по nodes и edges с GET graph | T-MCP-003 (#57) | integration | compose | T-MCP-007-01 | tests/integration/mcp/test_ac_mcp_007.py | граф core | none | planned |
| AC-MCP-008 | impact_analysis checkout с depth 3 содержит inventory и billing, distance не больше 3, truncated=false | T-MCP-003 (#57) | integration | compose | T-MCP-008-01 | tests/integration/mcp/test_ac_mcp_008.py | цепочка checkout, inventory, billing | none | planned |
| AC-MCP-009 | За один вызов инструмента клиент MCP использует только GET и один POST на /api/v1/search | T-MCP-001 (#55) | integration | compose | T-MCP-009-01 | tests/integration/mcp/test_ac_mcp_009.py | журнал HTTP-клиента MCP | none | planned |
| AC-MCP-010 | Impact центра с depth 1 на сиде из 201 соседа возвращает truncated=true и не больше 200 узлов | T-MCP-002 (#56) | integration | compose | T-MCP-010-01 | tests/integration/mcp/test_ac_mcp_010.py | scripts/seed_mcp_star.sql, тенант star, сервис center, n-001..n-201 | none | planned |
| AC-MCP-011 | В workflow CI mcp есть lint, unit с порогом 80 процентов и образ linux/amd64 и linux/arm64 | T-MCP-000 (#8) | contract | static | T-MCP-011-01 | tests/contract/mcp/test_ac_mcp_011.py | репозиторий daas-mcp, файл workflow | none | planned |

### INFRA

AC в модуле: 20.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-INFRA-001 | Базовый compose на arm64 не позже 120 с поднимает healthy postgres, qdrant, rabbitmq и nginx, GET /healthz nginx равен 200 | T-INFRA-001 (#9) | e2e-api | compose | T-INFRA-001-01 | tests/e2e/api/infra/test_ac_infra_001.py | чистый Docker arm64, compose без профиля | none | planned |
| AC-INFRA-002 | Профиль test поднимает llm-mock, llm-bridge, ci-emulator и процессы демо A, B и C | T-INFRA-002 (#13) | e2e-api | compose | T-INFRA-002-01 | tests/e2e/api/infra/test_ac_infra_002.py | compose --profile test, проект daas | mock | planned |
| AC-INFRA-003 | Nginx отправляет /api/healthz, /mcp/healthz и /bridge/healthz в свои сервисы, а / отдаёт фронтенд | T-INFRA-001 (#9) | e2e-api | compose | T-INFRA-003-01 | tests/e2e/api/infra/test_ac_infra_003.py | профиль test, запросы через nginx | none | planned |
| AC-INFRA-004 | В дереве нет файла .env кроме .env.example, в примере только пустой ключ и плейсхолдер change-me | T-INFRA-000 (#3) | contract | static | T-INFRA-004-01 | tests/contract/infra/test_ac_infra_004.py | рабочее дерево репозитория и .env.example | none | planned |
| AC-INFRA-005 | Ответ мока на схему project_map проходит JSON Schema, эмбеддинг фразы checkout имеет длину 1024 | T-INFRA-002 (#13) | integration | process | T-INFRA-005-01 | tests/integration/infra/test_ac_infra_005.py | фикстура project_map, POST /v1/chat/completions и /v1/embeddings | mock | planned |
| AC-INFRA-006 | Заголовок X-Daas-Mock-Error со значениями 429, 500, timeout и invalid_json действует на один запрос, следующий снова отдаёт фикстуру | T-INFRA-002 (#13) | integration | process | T-INFRA-006-01 | tests/integration/infra/test_ac_infra_006.py | один процесс llm-mock | mock | planned |
| AC-INFRA-007 | Bridge кладёт в inbox один json запроса с id, ролью, моделью, messages и deadline | T-INFRA-004 (#72) | integration | process | T-INFRA-007-01 | tests/integration/infra/test_ac_infra_007.py | analyzer-совместимый POST /v1/chat/completions | bridge | planned |
| AC-INFRA-008 | Первый источник завершает chat кодом 200, повтор того же content получает idempotent_replay=true | T-INFRA-005 (#73) | integration | process | T-INFRA-008-01 | tests/integration/infra/test_ac_infra_008.py | файл ответа и повторный HTTP | bridge | planned |
| AC-INFRA-009 | Ответ не по схеме project_map даёт 422 BRIDGE_SCHEMA, файл запроса остаётся в inbox | T-INFRA-005 (#73) | integration | process | T-INFRA-009-01 | tests/integration/infra/test_ac_infra_009.py | POST /bridge/answer/{id} с чужой схемой | bridge | planned |
| AC-INFRA-010 | Просроченный deadline уносит запрос в archive/expired, клиент получает 504, поздний answer получает 409 | T-INFRA-004 (#72) | integration | process | T-INFRA-010-01 | tests/integration/infra/test_ac_infra_010.py | deadline в прошлом | bridge | planned |
| AC-INFRA-011 | POST /emulate/push с валидным телом возвращает тот 202, который ответил core | T-INFRA-006 (#50) | integration | compose | T-INFRA-011-01 | tests/integration/infra/test_ac_infra_011.py | core принимает updates, тело эмулятора | none | planned |
| AC-INFRA-012 | В исходниках демо находятся вызов inventory, метод billing.Billing/Charge, топик stock.reserved и хост fraud-detector | T-E2E-001 (#74) | contract | static | T-INFRA-012-01 | tests/contract/infra/test_ac_infra_012.py | rg по каталогу demo-services, четыре строки из AC | none | planned |
| AC-INFRA-013 | Лимиты памяти базового compose совпадают с таблицей: postgres 512m, qdrant 1024m, rabbitmq 384m, nginx 64m, core 256m, analyzer 1024m, frontend 64m, mcp 256m | T-INFRA-001 (#9) | contract | static | T-INFRA-013-01 | tests/contract/infra/test_ac_infra_013.py | compose.yaml без профиля, ключ deploy.resources.limits.memory | none | planned |
| AC-INFRA-014 | Лимиты памяти профиля test: llm-mock и llm-bridge по 128m, ci-emulator, demo-a, demo-b и demo-c по 64m | T-INFRA-002 (#13), T-INFRA-006 (#50), T-INFRA-007 (#69), T-INFRA-008 (#70), T-INFRA-009 (#71), T-INFRA-004 (#72) | contract | static | T-INFRA-014-01 | tests/contract/infra/test_ac_infra_014.py | compose.yaml, сервисы профиля test | none | planned |
| AC-INFRA-016 | Заголовок X-Daas-Fixture-Key=checkout для схемы integrations берёт файл ключа, а не общий fixtures/integrations.json | T-INFRA-002 (#13) | integration | process | T-INFRA-016-01 | tests/integration/infra/test_ac_infra_016.py | mocks/llm-mock/fixtures/checkout/integrations.json и общий файл схемы | mock | planned |
| AC-INFRA-018 | file:///demo/a-checkout принимается с 202, file:///tmp/secret отклоняется с 400, healthz демо A, B и C отвечает ok | T-INFRA-002 (#13) | e2e-api | compose | T-INFRA-018-01 | tests/e2e/api/infra/test_ac_infra_018.py | профиль test, смонтированный /demo, сеть daas | mock | planned |
| AC-INFRA-019 | init-demo-repos.sh создаёт коммиты демо, fraud-detector, десяти boutique и svc-01..svc-10 с sha из init-shas.txt | T-INFRA-002 (#13) | integration | process | T-INFRA-019-01 | tests/integration/infra/test_ac_infra_019.py | demo-services без .git, docs/specs/demo-services/init-shas.txt | none | planned |
| AC-INFRA-020 | check_fixture_refs.py завершается кодом 0: пути существуют, end_line не больше файла, JSON проходит схему | T-INFRA-000 (#3) | contract | static | T-INFRA-020-01 | tests/contract/infra/test_ac_infra_020.py | mocks/llm-mock/fixtures и скрипт scripts/check_fixture_refs.py | none | planned |
| AC-INFRA-021 | Один элемент скрипта schema_fail срабатывает один раз, DELETE очищает очередь, коды 401 и 403 действуют на один запрос | T-INFRA-002 (#13) | integration | process | T-INFRA-021-01 | tests/integration/infra/test_ac_infra_021.py | POST /__mock/script и заголовок X-Daas-Mock-Error | mock | planned |
| AC-INFRA-022 | Образ analyzer с safe.directory клонирует file:///demo/a-checkout с чужим uid без ошибки dubious ownership | T-AN-004 (#20) | integration | compose | T-INFRA-022-01 | tests/integration/infra/test_ac_infra_022.py | образ analyzer, каталог /demo с чужим uid | none | planned |

### E2E

AC в модуле: 14.

| AC | Суть | Задачи | Уровень | Стенд | Тест | Файл | Данные | LLM | Статус |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| AC-E2E-001 | Init демо A, B и C укладывается в пределы и строит рёбра http, grpc и broker rabbitmq плюс узлы БД при любом порядке | T-E2E-001 (#74) | e2e-api | compose | T-E2E-001-01 | tests/e2e/api/test_ac_e2e_001.py | file:///demo/a-checkout, b-inventory, c-billing, пустой Postgres, лимит 60 с на job и 180 с на сценарий | mock | planned |
| AC-E2E-002 | В браузере у узла billing класс foreign-tenant и бейдж тенанта payments | T-E2E-001 (#74) | e2e-ui | compose | T-E2E-002-01 | tests/e2e/ui/ac-e2e-002.spec.ts | тенант shop выбран, Playwright | mock | planned |
| AC-E2E-003 | Пока сервиса fraud-detector нет, у billing видна пунктирная заглушка «не инициализирован» | T-E2E-001 (#74) | e2e-ui | compose | T-E2E-003-01 | tests/e2e/ui/ac-e2e-003.spec.ts | billing уже succeeded, Playwright | mock | planned |
| AC-E2E-004 | Регистрация fraud-detector заменяет заглушку не позже 10 с после SSE job.succeeded | T-E2E-001 (#74) | e2e-api | compose | T-E2E-004-01 | tests/e2e/api/test_ac_e2e_004.py | отпечаток http_host=fraud-detector.internal:8080, repo_url file:///demo/fraud-detector, тенант payments | mock | planned |
| AC-E2E-005 | Коммит B через эмулятор обновляет раздел overview и last documented sha | T-E2E-003 (#76) | e2e-api | compose | T-E2E-005-01 | tests/e2e/api/test_ac_e2e_005.py | file:///demo/a-checkout, фикстуры checkout triage local и minimal_edit, diff меньше порога | mock | planned |
| AC-E2E-006 | Десять сервисов Boutique дают ожидаемые gRPC-рёбра и узел redis db за 10 минут при любом порядке init | T-E2E-002 (#75) | e2e-api | compose | T-E2E-006-01 | tests/e2e/api/test_ac_e2e_006.py | file:///demo/boutique/{имя}, пин 5b608cb1dfe317d05e4f1bb8c99b7618452fde87, ключ фикстуры равен имени | mock | planned |
| AC-E2E-007 | Поиск «checkout» даёт exact первым, поиск «заказ» находит checkout среди первых пяти как hybrid | T-E2E-003 (#76) | e2e-api | compose | T-E2E-007-01 | tests/e2e/api/test_ac_e2e_007.py | документация checkout со словом заказ, тенант shop | mock | planned |
| AC-E2E-008 | MCP impact_analysis для checkout с depth 3 возвращает inventory и billing | T-E2E-003 (#76) | e2e-api | compose | T-E2E-008-01 | tests/e2e/api/test_ac_e2e_008.py | граф демо A, B и C | mock | planned |
| AC-E2E-009 | 100 реальных коммитов svc-01..svc-10 за 60 с принимаются с p95 меньше 200 мс, через 180 с DLQ этих job пуст | T-E2E-004 (#77) | load | compose | T-E2E-009-01 | tests/load/e2e/test_ac_e2e_009.py | file:///demo/load/svc-01 .. svc-10, фикстуры мока по именам, init уже succeeded | mock | planned |
| AC-E2E-010 | Скрипт 4+4 schema_fail роняет init в LLM_SCHEMA и DLQ; после очистки скрипта retry из админки доводит сервис до succeeded | T-E2E-001 (#74) | e2e-api | compose | T-E2E-010-01 | tests/e2e/api/test_ac_e2e_010.py | repo a-checkout, ключ svc-schema-fail, mocks/llm-mock/fixtures/svc-schema-fail/documentation.json, лимиты 90 с и 60 с | mock | planned |
| AC-E2E-011 | Коммит с archived=true делает узел checkout stale: opacity 0.45 и текст про неактуальную документацию | T-E2E-001 (#74) | e2e-ui | compose | T-E2E-011-01 | tests/e2e/ui/ac-e2e-011.spec.ts | свежий init-demo-repos.sh, правка daas-meta.json только в .demo-work/a-checkout, Playwright | mock | planned |
| AC-E2E-012 | Три коммита одного сервиса с паузой меньше 10 с склеиваются в один update с head_sha третьего коммита | T-E2E-001 (#74) | e2e-api | compose | T-E2E-012-01 | tests/e2e/api/test_ac_e2e_012.py | checkout уже инициализирован, окно закрывается не позже 30 с тишины | mock | planned |
| AC-E2E-013 | Документация A, B и C на mock проходит порог кириллицы, имеет overview и паспорт, kind интеграций совпадают со спеками сервисов | T-E2E-001 (#74) | docs-quality | compose | T-E2E-013-01 | tests/docs-quality/e2e/test_ac_e2e_013.py | init checkout, inventory и billing, режим mock | mock | planned |
| AC-E2E-014 | Прогон real вне обязательного CI: checkout succeeded, бюджет токенов, кириллица, паспорт и интеграции http, grpc и db | T-E2E-002 (#75) | docs-quality | compose | T-E2E-014-01 | tests/docs-quality/e2e/test_ac_e2e_014.py | DAAS_LLM_PROVIDER=real, один сервис checkout, метка запуска real-llm | real | planned |

## Примечания

- AC-CORE-012: Реализовано в https://github.com/t1menar/daas-core/pull/9, sha мёрджа 1c907dd19e7a47cd56cf86217cdc9b015db35fd5.
- AC-CORE-013: Реализовано в https://github.com/t1menar/daas-core/pull/10, sha мёрджа e9c24a0fcbbcc1b65fe4a8575f0509678ae79da6.
- AC-CORE-014: Реализовано в https://github.com/t1menar/daas-core/pull/11, sha мёрджа 7c614321c227aae56462b03b44da42e3308a34ed. Тесты: internal/graph/service_test.go (TestACCore014OneLineBidirectionalBadge, TestUIStateAssumedWhenAnyNotHigh, TestInactiveDoesNotChangeLine, TestUnidirectionalKeepsArrow), internal/graph/handler_test.go (TestHandlerGraphJSON), internal/graph/db_test.go (TestDBACCore014OneLine).
- AC-CORE-015: Реализовано в https://github.com/t1menar/daas-core/pull/11, sha мёрджа 7c614321c227aae56462b03b44da42e3308a34ed. Тесты: internal/graph/service_test.go (TestACCore015Foreign), internal/graph/handler_test.go (TestHandlerGraphJSON), internal/graph/db_test.go (TestDBACCore015Foreign).
- AC-CORE-026: Ветка «профиль не равен test» идёт на testcontainers без профиля test.
- AC-CORE-040: Реализовано в https://github.com/t1menar/daas-core/pull/9, sha мёрджа 1c907dd19e7a47cd56cf86217cdc9b015db35fd5.
- AC-CORE-049: Реализовано в https://github.com/t1menar/daas-core/pull/11, sha мёрджа 7c614321c227aae56462b03b44da42e3308a34ed. Тесты: internal/graph/service_test.go (TestACCore049ImpactChain, TestImpactIncomingAndStub, TestImpactVisitsNodeOnce, TestImpactTruncatesAt200), internal/graph/handler_test.go (TestHandlerPairImpactAndErrors), internal/graph/db_test.go (TestDBACCore049Impact).
- AC-CORE-064: В файле приёмки этот заголовок стоит ниже AC-CORE-065. Смысл критерия от порядка заголовков не зависит.
- AC-ANALYZER-003: Критерий общий для задач tree-sitter и шага api. Владелец AC - T-AN-009. Реализовано в https://github.com/t1menar/daas-analyzer/pull/10, sha мёрджа 4cdc79eebeaffdb5d4188ebf511708353308953a. Тесты: tests/test_api.py::test_ac_analyzer_003_go_route_code_path_and_unparsed_rs, tests/test_api_db.py::test_ac_analyzer_003_go_route_code_path_and_unparsed_rs.
- AC-ANALYZER-018: Исполняемый повтор reaper описан в AC-CORE-055. Сторожевой тест проверяет, что в analyzer нет своего reaper, и что heartbeat не пишется, когда job уже не в running и не в waiting_llm.
- AC-ANALYZER-037: Реализовано в https://github.com/t1menar/daas-analyzer/pull/8, sha мёрджа 193967980efc6c0b4561cf8f70c8e0a15c0accba.
- AC-ANALYZER-038: Реализовано в https://github.com/t1menar/daas-analyzer/pull/9, sha мёрджа c657c2550940a172913912bdb1b2065851c05d05. Тесты: tests/test_modules.py::test_ac_analyzer_038_restart_skips_llm_and_keeps_catalog, tests/test_modules_db.py::test_ac_analyzer_038_db_restart_keeps_catalog_and_skips_llm.
- AC-FRONTEND-001: Реализовано в https://github.com/t1menar/daas-frontend/pull/3, sha мёрджа 0ad56c2068450a7d6e33309d90bc1b84467f2292.
- AC-FRONTEND-002: Реализовано в https://github.com/t1menar/daas-frontend/pull/3, sha мёрджа 0ad56c2068450a7d6e33309d90bc1b84467f2292.
- AC-FRONTEND-003: Реализовано в https://github.com/t1menar/daas-frontend/pull/4, sha мёрджа a6be2c6fa5d22e20f5c27dd287b8ea518bda3428. Тесты: src/screens/service-form.test.tsx (пустое target_branch, ссылка, группа логов, переход на граф после 202, тенант из селектора), src/lib/service.test.ts, src/api/service-write.test.ts, e2e/service-form.pw.ts.
- AC-FRONTEND-004: Второй файл измеряет раскладку 500 узлов без браузера. Оба файла обязательны для passed.
- AC-FRONTEND-024: Реализовано в https://github.com/t1menar/daas-frontend/pull/3, sha мёрджа 0ad56c2068450a7d6e33309d90bc1b84467f2292.
- AC-CIRUNNER-004: Владелец AC - T-CI-003.
- AC-CIRUNNER-012: Владелец AC - T-CI-000.
- AC-INFRA-014: Общий критерий лимитов памяти профиля test. Отдельный функциональный AC у задач демо A, B и C в бэклоге не указан.
- AC-E2E-011: На часах профиля test коммит 2026-12-01 свежий. Stale в этом сценарии только из-за archived.
- AC-E2E-014: Вне обязательного CI, метка запуска real-llm. Ключ только из окружения DAAS_LLM_API_KEY.

## Сводка покрытия

Число AC в матрице: 208. Число AC на теге spec-v1.1: 208.

Считаются критерии, не файлы. Дополнительный файл есть только у AC-FRONTEND-004.

### По модулям и уровням

| Модуль | AC | contract | integration | e2e-api | e2e-ui | load | docs-quality |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CORE | 67 | 2 | 63 | 0 | 0 | 2 | 0 |
| ANALYZER | 50 | 1 | 48 | 1 | 0 | 0 | 0 |
| FRONTEND | 34 | 1 | 0 | 0 | 33 | 0 | 0 |
| CIRUNNER | 12 | 3 | 9 | 0 | 0 | 0 | 0 |
| MCP | 11 | 1 | 10 | 0 | 0 | 0 | 0 |
| INFRA | 20 | 5 | 11 | 4 | 0 | 0 | 0 |
| E2E | 14 | 0 | 0 | 8 | 3 | 1 | 2 |
| Итого | 208 | 13 | 141 | 13 | 36 | 3 | 2 |

### По модулям и режиму LLM

| Модуль | none | mock | bridge | real |
| --- | --- | --- | --- | --- |
| CORE | 67 | 0 | 0 | 0 |
| ANALYZER | 14 | 35 | 1 | 0 |
| FRONTEND | 1 | 33 | 0 | 0 |
| CIRUNNER | 12 | 0 | 0 | 0 |
| MCP | 11 | 0 | 0 | 0 |
| INFRA | 10 | 6 | 4 | 0 |
| E2E | 0 | 13 | 0 | 1 |
| Итого | 115 | 87 | 5 | 1 |

### По стендам

| Стенд | AC |
| --- | --- |
| static | 13 |
| testcontainers | 111 |
| process | 18 |
| compose | 64 |
| k6 | 2 |
| Итого | 208 |
