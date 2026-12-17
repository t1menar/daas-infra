# Приёмка daas-core

### AC-CORE-001

Given база с организацией default и без тенантов
When клиент отправляет POST /api/v1/tenants с именем shop
Then ответ 201, в теле id и deploy_token_set=false, повторный POST с тем же именем даёт 409 CONFLICT

### AC-CORE-002

Given два тенанта shop и payments
When клиент запрашивает GET /api/v1/tenants
Then ответ 200 содержит оба имени и не содержит ciphertext

### AC-CORE-003

Given тенант shop
When POST сервиса checkout с repo_url https://github.com/example/checkout
Then ответ 202, есть service_id и job_id, статус job queued, в outbox есть событие job.init

### AC-CORE-004

Given тело без target_branch
When сервис создан
Then target_branch пустой и target_branch_source=default
Given тело с target_branch main
When сервис создан
Then source=explicit и ветка main

### AC-CORE-005

Given deploy_token sample-token
When тенант создан
Then в колонке ciphertext есть префикс v1:, GET тенанта не содержит эту строку и подстроку sample-token

### AC-CORE-006

Given обновление с sha уже лежит в job_commit
When тот же POST повторён
Then 202, тот же job_id, idempotent_replay=true, второй job не создан

### AC-CORE-007

Given два sha одного сервиса пришли с паузой меньше 30 секунд
When окно закрылось по тишине
Then один job update, head_sha равен второму sha, в job_commit две строки

### AC-CORE-008

Given update этого сервиса уже running
When приходит новый sha
Then создаётся второй job в статусе batching, running job не меняется, в очереди нет второго job.update до завершения первого

### AC-CORE-009

Given несжатый diff равен 524288 байт
When POST updates
Then 202 и force_full_reanalysis=false
Given несжатый diff равен 524289 байт и меньше жёсткого предела
Then 202 и force_full_reanalysis=true
Given gzip равен 1048576 байт
Then 202
Given gzip равен 1048577 байт
Then 413 DIFF_TOO_LARGE и job нет

### AC-CORE-010

Given у сервиса last_documented_sha равен 0123456789abcdef0123456789abcdef01234567 и ветка main уже резолвлена
When GET last-documented-sha
Then 200, sha равен 0123456789abcdef0123456789abcdef01234567, documented_at не null
Given ветка ещё пустая
Then 409 SERVICE_NOT_READY

### AC-CORE-011

Given analyzer остановлен, сервис готов, ветка main
When 100 валидных POST updates равномерно за 60 с
Then каждый ответ 202, p95 времени ответа меньше 200 мс

### AC-CORE-012

Given у сервиса manual-ссылка и auto-ссылка repo
When GET passport
Then обе есть, у manual source=manual, значений env нет

### AC-CORE-013

Given раздел overview и две версии
When GET sections/overview и GET versions
Then тело текущей версии и список версий от новой к старой

### AC-CORE-014

Given интеграции HTTP и gRPC в обе стороны между парой
When GET graph
Then одна линия, bidirectional=true, badge.http и badge.grpc совпадают с числом активных интеграций

### AC-CORE-015

Given query tenant_id указывает на shop, узел billing в payments
When GET graph
Then узел billing в ответе и foreign=true

### AC-CORE-016

Given алиас сервиса равен checkout и есть чанк с другим текстом
When POST search query checkout и tenant_id
Then первый элемент match_type=exact и service_name checkout

### AC-CORE-017

Given в outbox есть sse-событие job.started
When клиент открывает GET /api/v1/events
Then заголовки Content-Type text/event-stream, Cache-Control no-cache, X-Accel-Buffering no, есть строка retry: 3000, кадр id и event job.started, heartbeat без id приходит не позже 16 с

### AC-CORE-018

Given Last-Event-ID меньше минимального сохранённого sse id
When GET events
Then 409 EVENT_ID_EXPIRED и тело JSON, не поток

### AC-CORE-019

Given job failed и attempt равен 4
When POST /api/v1/ops/jobs/{id}/retry
Then ответ 202, статус queued, attempt равен 5
Given job failed и attempt равен 5
Then ответ 409 и код JOB_NOT_RETRYABLE
Given job succeeded
Then ответ 409 и код JOB_NOT_RETRYABLE

### AC-CORE-020

Given сервис без активного reanalyze
When POST /api/v1/ops/services/{id}/reanalyze
Then ответ 202 и новый job kind reanalyze
Given активный reanalyze уже есть
Then ответ 409 и код CONFLICT

### AC-CORE-021

Given сервис без активного diagnose
When POST /api/v1/ops/jobs/{id}/diagnose
Then ответ 202 и job kind diagnose
Given активный diagnose уже есть
Then ответ 409 и код CONFLICT

### AC-CORE-022

Given открытая строка DLQ
When POST /api/v1/ops/dlq/{id}/retry
Then ответ 202, статус retried и сообщение снова в daas.jobs
When POST discard на другой открытой строке
Then ответ 200, статус discarded и в брокер ничего не ушло
When повторный discard
Then 409 CONFLICT

### AC-CORE-023

Given два stub, у каждого одна интеграция, и сервис-цель
When POST /api/v1/ops/stubs/{id}/link только для первого
Then ответ 200, интеграция первого смотрит на сервис, первый stub удалён, второй stub и его интеграция на месте

### AC-CORE-024

Given сервис B, на который ссылается A
When DELETE B
Then GET B даёт 404, у A цель стала stub с подписью не инициализирован

### AC-CORE-025

Given stub с отпечатком, который появился у нового сервиса после init
When отработал job.resolve
Then stub заменён, событие resolver.stub.replaced записано

### AC-CORE-026

Given DAAS_PROFILE=test, DAAS_CLOCK_NOW на 91 день позже last_commit_at, archived=false и staleness=fresh
When reaper сделал один цикл
Then staleness=stale, staleness_reason=no_commits, и GET passport возвращает эти два поля
Given DAAS_PROFILE=test, archived=true и archived_known=true, DAAS_CLOCK_NOW на 1 день позже last_commit_at
When reaper сделал один цикл
Then staleness=stale и staleness_reason=archived
Given DAAS_PROFILE не равен test и DAAS_CLOCK_NOW задан
Then порог считается от системных часов, переменная часов не читается

### AC-CORE-027

Given analyzer вставил outbox в транзакции
When диспетчер core сделал цикл
Then state=published и в RabbitMQ одно сообщение

### AC-CORE-028

Given POST тенанта без имени
When запрос обработан
Then 400 VALIDATION_ERROR и details.field=name

### AC-CORE-029

Given manual-ссылка
When анализатор под ролью daas_analyzer обновляет паспорт и переписывает auto-ссылки
Then manual-ссылка на месте, попытка UPDATE manual этой ролью получает SQLSTATE 42501

### AC-CORE-030

Given один update в статусе running
When второй update пытаются перевести в queued
Then в базе по-прежнему не больше одного update в queued, running или waiting_llm

### AC-CORE-031

Given в тенанте 250 сервисов с возрастающими id
When GET списка с limit 100 без cursor
Then в ответе 100 элементов и next_cursor равен id сотого
When GET с этим cursor
Then 100 элементов с 101-го по 200-й, пересечения с первой страницей нет

### AC-CORE-032

Given job update в статусе batching и две строки job_commit
When POST /api/v1/ops/jobs/{id}/cancel
Then ответ 200, статус cancelled, строк job_commit этого job больше нет
Given job в статусе running
When POST cancel
Then ответ 409 и код JOB_NOT_CANCELLABLE, статус остаётся running

### AC-CORE-033

Given фикстура [alias-fixtures.md](../specs/demo-services/alias-fixtures.md): у shop/checkout и payments/billing алиас pay-api
When отработал resolve для shop/inventory с target_alias pay-api
Then target_service_id равен checkout, узла ambiguous нет, billing целью не стал

### AC-CORE-034

Given в shop алиаса ledger нет, он есть у payments/billing и audit/reporter, подсказка уверенности была high
When отработал resolve для shop/inventory с target_alias ledger
Then stub с stub_key alias:ledger, ambiguous=true, подпись неоднозначно, кандидаты ровно billing и reporter, target_service_id пустой, confidence=medium и не high

### AC-CORE-035

Given в shop алиаса fraud-api нет и он есть только у payments/billing
When отработал resolve для shop/inventory с target_alias fraud-api
Then target_service_id равен billing, ambiguous=false, список кандидатов пуст

### AC-CORE-036

Given в shop у checkout уже есть алиас pay-api
When POST второго сервиса в shop с aliases ["pay-api"]
Then ответ 409, код CONFLICT, details.field=aliases, вторая строка сервиса не создана
Given тот же aliases ["pay-api"] у нового сервиса в тенанте ops
Then ответ 202 и алиас записан

### AC-CORE-037

Given два сервиса в разных тенантах с одним fingerprint http_host=shared:8080 и вызывающий в третьем тенанте без своего совпадения, target_alias пустой
When отработал resolve
Then stub ambiguous=true, stub_key fingerprint:http_host:shared:8080, два кандидата, confidence=medium и не high
Given тот же отпечаток есть и у сервиса в тенанте вызывающего
Then ребро на сервис своего тенанта, ambiguous=false

### AC-CORE-038

Given сервис на stack Go и log selector payments-api, другой сервис на stack Go без такого selector
When POST /search с stack=go и log_selector_prefix=payments-
Then в items только первый сервис
Given нет совпадений
Then ответ 200 и items пустой

### AC-CORE-039

Given фикстура daas-core/tests/load/seed.sql, seed 2000, 2000 сервисов в 10 тенантах, у каждого сервиса 2 интеграции, всего 4000 рёбер
When k6 на хосте, не в контейнере, 50 VU 5 минут бьёт http://127.0.0.1:8080, think time 1 с, доля запросов 40 процентов список, 30 паспорт, 20 граф, 10 поиск
Then p95 списка, паспорта и search меньше 500 мс, p95 graph меньше 2000 мс, доля ответов не 2xx меньше 1 процента

### AC-CORE-040

Given у сервиса manual-группа логов и auto-группа
When PATCH /api/v1/ops/services/{id} передаёт другой список log_groups и непустой target_branch
Then manual-группы заменены целиком, auto-группа на месте, target_branch_source=explicit

### AC-CORE-041

Given тенант с deploy_token_set=true
When PATCH с clear_deploy_token=true
Then ответ 200 и deploy_token_set=false
When DELETE тенанта
Then ответ 204, повторный GET даёт 404

### AC-CORE-042

Given repo_url http://example.com/a или repo_path ../x
When POST сервиса
Then 400 VALIDATION_ERROR
Given repo_url https://github.com/example/../checkout или file:///demo/a/../b
When POST сервиса
Then 400 VALIDATION_ERROR и details.field=repo_url

### AC-CORE-043

Given сервис удалён
When повторный DELETE
Then 404 SERVICE_NOT_FOUND

### AC-CORE-044

Given Postgres недоступен
When GET /readyz
Then 503 NOT_READY

### AC-CORE-045

Given любой ответ core, включая 404
When смотрят заголовки
Then есть X-Trace-Id в формате UUID

### AC-CORE-046

Given sse-события двух тенантов
When GET /events?tenant_id= одного
Then в потоке только его события и события с пустым tenant
Given событие старше DAAS_SSE_RETENTION_HOURS и state=published
When тест вызывает SweepPublishedOnce
Then строки больше нет. Тот же use case крутится раз в DAAS_SSE_CLEAN_INTERVAL_SEC, по умолчанию 3600. Тест час не ждёт

### AC-CORE-047

Given один и тот же payload доставлен в q.dlq дважды
When приёмник записал dlq_message
Then строка одна, второй раз только consumer_inbox с тем же sha256

### AC-CORE-048

Given job running, heartbeat старше 90 с, attempt равен 5
When reaper сработал
Then статус failed, код JOB_STALE, в outbox routing_key dlq.job

### AC-CORE-049

Given сервисы A, B, C, D и рёбра A-B, B-C, C-D
When GET /api/v1/services/{A}/impact?depth=3
Then ответ 200, items ровно B distance 1, C distance 2, D distance 3

### AC-CORE-050

Given нет exact-совпадения и в Qdrant есть точка
When POST /search
Then первый элемент match_type=hybrid и score посчитан RRF с k=60

### AC-CORE-051

Given ciphertext записан текущим ключом, deploy_token_key_version=1, DAAS_TOKEN_ENCRYPTION_KEY_PREVIOUS тоже задан
When GET /internal/tenants/{id}/git-credential
Then token расшифрован текущим ключом, предыдущий ключ не вызывался, ciphertext не переписан, колонка осталась 1

### AC-CORE-052

Given репозиторий daas-core
When смотрят workflow CI
Then есть job lint, unit с порогом 80 процентов и сборка linux/amd64 и linux/arm64

### AC-CORE-053

Given процесс core без DAAS_DATABASE_URL
When старт
Then код выхода 1 и лог CONFIG_INVALID
Given URL задан
When GET /healthz
Then 200 и status=ok

### AC-CORE-054

Given файл миграции 000001_init.up.sql
When сравнивают с docs/data/postgres-ddl.sql без строк BEGIN и COMMIT
Then тексты совпадают

### AC-CORE-055

Given heartbeat старше 90 секунд и attempt равен 1
When reaper сработал
Then job снова queued, attempt равен 2, в outbox новое сообщение exchange=daas.retry

### AC-CORE-056

Given 19 коммитов в одном batching
When приходит 20-й sha
Then в той же транзакции POST статус становится queued
When приходит 21-й sha
Then это новый job batching, в первом 20 коммитов

### AC-CORE-057

Given коммиты приходят каждую секунду дольше 120 с и число ещё меньше 20
When created_at первого старше 120 с
Then job переведён в queued, даже если тишина не наступила

### AC-CORE-058

Given target_branch сервиса main
When POST updates с branch develop
Then 409 BRANCH_MISMATCH и job_commit не создан

### AC-CORE-059

Given 81 файл в updates и размер diff ниже порога байт
When POST updates
Then 202 и force_full_reanalysis=true
Given повтор того же sha, job уже succeeded
Then 202, тот же job_id, idempotent_replay=true, status=succeeded

### AC-CORE-060

Given тенант с deploy-токеном
When analyzer вызывает GET http://core:8080/internal/tenants/{id}/git-credential
Then ответ 200, token равен исходному plaintext, в логе core этой строки нет
When тот же путь запрошен через Nginx на порту 8080
Then 404

### AC-CORE-061

Given оператор переложил прежний текущий ключ в DAAS_TOKEN_ENCRYPTION_KEY_PREVIOUS и поставил новый текущий, колонка deploy_token_key_version осталась 1, ciphertext ещё на прежнем ключе
When GET /internal/tenants/{id}/git-credential
Then текущий ключ ciphertext не открыл, token расшифрован предыдущим ключом, в той же транзакции ciphertext переписан новым текущим ключом и deploy_token_key_version=1
Given version=1 и текущий ключ открывает ciphertext
Then предыдущий ключ не используется
Given ciphertext не открывает ни текущий ключ, ни предыдущий
When GET /internal/tenants/{id}/git-credential
Then 500, код TOKEN_DECRYPT_FAILED, ciphertext и deploy_token_key_version не изменились, в логе нет token

### AC-CORE-062

Given шаг integrations вернул одну БД имени checkout
When транзакция шага закоммитилась
Then есть graph_node kind=service этого сервиса и kind=database с label checkout db и owner_service_id
Then интеграция kind=db имеет target_node_id этого узла и пустой target_service_id

### AC-CORE-063

Given batching job уже хранит diff_gzip первого POST и файл README.md status=modified
When второй POST того же окна шлёт новый gzip и тот же path со status=deleted
Then diff_gzip равен байтам второго gzip, у README.md одна строка job_file и status=deleted
Given второй POST превысил порог файлов
Then force_full_reanalysis=true и diff_gzip NULL

### AC-CORE-065

Given init inventory раньше billing и resolve inventory создал stub topic:stock.reserved
When init billing succeeded и его ResolveJob закончился
Then stub снят, ребро идёт от inventory к billing, в SSE есть resolver.stub.replaced, повторный ResolveJob не создаёт второе такое ребро

### AC-CORE-064

Given у inventory интеграция broker direction=out и fingerprint stock.reserved, у billing интеграция broker direction=in с тем же fingerprint
When resolve закончился
Then ребро идёт от inventory к billing
Given у того же топика и протокола два consumer
Then от inventory идут два ребра, по одному на каждого, stub ambiguous не создаётся

### AC-CORE-066

Given init billing раньше inventory, у billing есть consumer stock.reserved protocol rabbitmq, заглушки topic:stock.reserved ещё нет
When init inventory succeeded и его ResolveJob закончился
Then ребро идёт от inventory к billing, повторный ResolveJob не создаёт второе такое ребро

### AC-CORE-067

Given producer inventory и первый consumer billing уже связаны ребром stock.reserved protocol rabbitmq, заглушка снята
When появляется второй consumer того же топика и протокола и его ResolveJob закончился
Then от inventory два ребра, по одному на каждого consumer, ambiguous=false, повторный resolve не добавляет второе ребро на billing
