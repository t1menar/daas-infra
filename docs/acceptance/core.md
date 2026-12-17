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

Given несжатый diff больше 524288 байт и меньше жёсткого предела
When POST updates
Then 202 и force_full_reanalysis=true
Given gzip больше 1048576 байт
Then 413 DIFF_TOO_LARGE и job нет

### AC-CORE-010

Given у сервиса last_documented_sha равен 0123456789abcdef0123456789abcdef01234567 и ветка main уже резолвлена
When GET last-documented-sha
Then 200, sha равен 0123456789abcdef0123456789abcdef01234567, documented_at не null
Given ветка ещё пустая
Then 409 SERVICE_NOT_READY

### AC-CORE-011

Given сервис готов
When CI шлёт валидный POST updates
Then ответ 202 приходит без ожидания анализатора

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
Then поток содержит строку id, event job.started и JSON data, затем heartbeat без id

### AC-CORE-018

Given Last-Event-ID меньше минимального сохранённого sse id
When GET events
Then 409 EVENT_ID_EXPIRED и тело JSON, не поток

### AC-CORE-019

Given job failed и attempt меньше 5
When POST retry
Then статус queued и attempt увеличен на 1
Given job succeeded
Then 409 JOB_NOT_RETRYABLE

### AC-CORE-020

Given сервис без активного reanalyze
When POST reanalyze
Then 202 и новый job kind reanalyze

### AC-CORE-021

Given сервис без активного diagnose
When POST diagnose
Then 202 и job kind diagnose

### AC-CORE-022

Given открытая строка DLQ
When POST retry
Then статус retried и сообщение снова в daas.jobs
When POST discard на другой открытой строке
Then статус discarded и в брокер ничего не ушло
When повторный discard
Then 409 CONFLICT

### AC-CORE-023

Given stub и сервис-цель
When POST link
Then интеграции смотрят на сервис, stub удалён, если ссылок не осталось

### AC-CORE-024

Given сервис B, на который ссылается A
When DELETE B
Then GET B даёт 404, у A цель стала stub с подписью не инициализирован

### AC-CORE-025

Given stub с отпечатком, который появился у нового сервиса после init
When отработал job.resolve
Then stub заменён, событие resolver.stub.replaced записано

### AC-CORE-026

Given last_commit_at ровно на 91 день раньше текущего времени, archived=false и staleness=fresh
When reaper сделал один цикл
Then staleness=stale, staleness_reason=no_commits, и GET passport возвращает эти два поля
Given archived=true и archived_known=true, коммит моложе 90 дней
When reaper сделал один цикл
Then staleness=stale и staleness_reason=archived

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

Given в тенанте 250 сервисов
When GET списка с limit 100
Then в ответе 100 элементов и next_cursor равен id сотого, полный граф отдельным запросом содержит все узлы этих сервисов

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
