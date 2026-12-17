# Приёмка daas-analyzer

### AC-ANALYZER-001

Given init упал после успешного шага modules
When процесс подняли и сообщение пришло снова
Then project_map и modules не вызывают LLM, шаг api начинается заново

### AC-ANALYZER-002

Given job_step modules уже succeeded и input_hash совпал
When шаг запускается
Then клиента LLM нет в журнале вызовов этого шага

### AC-ANALYZER-003

Given репозиторий на Go и файл example.rs
When шаг api закончен
Then у Go-маршрута есть code_path из tree-sitter, а example.rs перечислен во входе LLM как unparsed

### AC-ANALYZER-004

Given ответ documentation с долей кириллицы 0.2 и ровно 20 буквами вне кода
When валидация шага
Then ошибка RUSSIAN_RATIO и раздел не записан
Given 19 букв и доля 0.2
Then проверка пропущена и раздел записан
Given 20 букв и доля 0.5
Then раздел записан

### AC-ANALYZER-005

Given source_ref на missing.go, которого нет в клоне
When валидация
Then SOURCE_REF_MISSING и транзакция документации откатилась

### AC-ANALYZER-006

Given сумма токенов шагов достигла 1000000
When следующий вызов модели собирается стартовать
Then job failed с TOKEN_BUDGET_EXCEEDED, последний успешный job_step на месте

### AC-ANALYZER-007

Given скрипт мока на роль ANALYSIS и схему project_map отвечает 429 на 4 вызова, затем роль FALLBACK отвечает валидной схемой
When шаг project_map
Then job_step succeeded, в журнале 4 вызова ANALYSIS и 1 вызов FALLBACK

### AC-ANALYZER-008

Given скрипт мока на роль ANALYSIS отвечает 401
When шаг стартует
Then код LLM_AUTH и вызова роли FALLBACK в журнале нет

### AC-ANALYZER-009

Given triage вернул cosmetic
When update завершился
Then текст разделов тот же, last_documented_sha равен head, в outbox нет строки с routing_key job.index

### AC-ANALYZER-010

Given force_full_reanalysis=true
When update обрабатывается
Then triage не вызывается и выполняются шесть шагов init

### AC-ANALYZER-011

Given local-правка одного раздела прошла валидацию
When транзакция коммитится
Then есть новая doc_section_version, outbox index и sse в той же транзакции, соседний раздел не изменён

### AC-ANALYZER-012

Given изменился один чанк из двух
When индексатор обработал сообщение
Then upsert только у изменённого id, второй content_hash в Qdrant прежний

### AC-ANALYZER-013

Given один и тот же service_id, section_id и ordinal
When id чанка считают дважды
Then UUID совпадают и не зависят от текста

### AC-ANALYZER-014

Given полная переиндексация дописала все точки
When сверка count совпала
Then алиас docs_active указывает на новую коллекцию
Given count не совпал
Then алиас остаётся на старой и job failed INDEX_COUNT_MISMATCH

### AC-ANALYZER-015

Given алиас смотрит на коллекцию det_v1
When индексатор пишет вектор bge_m3
Then ошибка EMBEDDING_SOURCE_MISMATCH и точек в коллекции не прибавилось

### AC-ANALYZER-016

Given текст checkout
When mock и analyzer в режиме deterministic считают вектор
Then оба вектора длины 1024 совпадают поэлементно

### AC-ANALYZER-017

Given provider=bridge
When воркер записал waiting_llm и heartbeat
Then сообщение RabbitMQ уже ack, а шаг ещё не succeeded

### AC-ANALYZER-018

Этот критерий не прогоняется отдельно. Повтор reaper описан в AC-CORE-055. Analyzer reaper не содержит и перестаёт писать heartbeat, когда job уже не running и не waiting_llm.

### AC-ANALYZER-019

Given диагност вернул JSON примера diagnostic
When job завершился
Then diagnose_report в GET job равен этому JSON и body_md разделов не изменился

### AC-ANALYZER-020

Given DAAS_GITHUB_API_URL указывает на локальный фикстурный сервер, репозиторий example/archived-demo, ответ 200 с archived=true
When init дошёл до git
Then service.archived=true и archived_known=true, запрос ушёл только на этот URL
Given тот же сервер отвечает 403
Then archived_known=false и init не падает по этой причине
Given file:// демо с daas-meta.json
Then дата берётся из файла, HTTP к фикстурному API нет

### AC-ANALYZER-021

Given ключ в env равен `Bearer sample-key` с пробелами по краям
When клиент ставит заголовок
Then Authorization равен `Bearer sample-key` без второго Bearer

### AC-ANALYZER-022

Given после triage minimal-edit получил постоянную ошибку LLM_SCHEMA
When job стал failed
Then last_documented_sha прежний, attempt не вырос, в DLQ есть конверт, паспорт по-прежнему отдаёт старый sha

### AC-ANALYZER-023

Given repo_url file:///demo/missing и каталога нет, git завершился не по таймауту
When init
Then job failed, error_code=GIT_CLONE, attempt не вырос

### AC-ANALYZER-024

Given ls-remote не содержит целевую ветку
When init
Then error_code=GIT_BRANCH_NOT_FOUND и last_commit_at не записан

### AC-ANALYZER-025

Given в PATH подложен скрипт git из testdata/git-reject-auth, он пишет в stderr Authentication failed и выходит с кодом 128
When init
Then error_code=GIT_AUTH и attempt не вырос

### AC-ANALYZER-026

Given target_branch пустой и source=default, ls-remote HEAD указывает на main
When подготовка git
Then target_branch=main и source остаётся default

### AC-ANALYZER-027

Given потолок шага project_map 80000, провайдер не прислал usage, промпт и ответ вместе 320004 символа
When шаг заканчивается
Then оценка ceil(320004/4) равна 80001, error_code=STEP_TOKEN_CEILING, предыдущий успешный шаг на месте

### AC-ANALYZER-028

Given triage class=structural и перечислены разделы
When update
Then вызывается шаг integrations и minimal-edit этих разделов

### AC-ANALYZER-029

Given minimal-edit с end_line больше числа строк файла
When валидация
Then запись не коммитится
Given body_md длиной 20001
Then запись не коммитится
Given body_md длиной 20000 и валидные строки
Then запись коммитится

### AC-ANALYZER-030

Given embeddings три раза отвечают 500 и режима deterministic нет
When шаг индексации
Then error_code=EMBEDDING_FAILED

### AC-ANALYZER-031

Given embeddings вернули 1023 числа
When проверка
Then error_code=EMBEDDING_DIM_MISMATCH и точка не записана

### AC-ANALYZER-032

Given алиас коллекции сменился в середине full_rebuild
When сверка
Then job failed и error_code=INDEX_ALIAS_MOVED

### AC-ANALYZER-033

Given нет таблицы schema_migrations
When старт analyzer
Then код выхода не 0 и лог MIGRATIONS_MISSING

### AC-ANALYZER-034

Given провайдер не прислал usage, промпт и ответ вместе 40 символов
When шаг пишет token_usage
Then записано 10 и output.usage_estimated=true

### AC-ANALYZER-035

Given реанализ вернул набор разделов без прежнего slug old
When транзакция init-пайплайна с source=reanalyze
Then раздел old удалён вместе с его чанками

### AC-ANALYZER-036

Given DAAS_LLM_MAX_CONCURRENCY=2 и мок считает одновременные запросы
When analyzer держит два вызова и третий готов стартовать
Then мок не видит третий запрос, пока один из двух не завершился, и analyzer не отвечает клиенту кодом 429

### AC-ANALYZER-037

Given пустое description сервиса и ответ project_map с description и stack
When шаг succeeded
Then description и stack записаны

### AC-ANALYZER-038

Given шаг modules вернул JSON по схеме
When процесс перезапущен
Then LLM modules не вызывается повторно при том же input_hash

AC-ANALYZER-039: изъят. Номер пропущен при нумерации, критерия с этим номером не было, номер не переиспользуется.

### AC-ANALYZER-040

Given ответ integrations с одним http и fingerprint
When шаг succeeded
Then в integration и fingerprint есть эта строка

### AC-ANALYZER-041

Given в разделе блок mermaid с синтаксической ошибкой
When шаг documentation сохраняет раздел
Then body_md содержит этот блок, job не падает из-за mermaid

### AC-ANALYZER-042

Given репозиторий daas-analyzer
When смотрят workflow CI
Then есть lint, unit с порогом 80 процентов и образ linux/amd64 и linux/arm64

### AC-ANALYZER-043

Given нет DAAS_ANALYZER_DATABASE_URL
When старт
Then код выхода 1 и лог CONFIG_INVALID

### AC-ANALYZER-044

Given DAAS_PROFILE=test и DAAS_CLOCK_NOW на 91 день позже last_commit_at, archived=false
When подготовка git закончилась, reaper ещё не бегал
Then analyzer уже записал staleness=stale и staleness_reason=no_commits

AC-ANALYZER-045: изъят. Номер пропущен при нумерации, критерия с этим номером не было, номер не переиспользуется.

### AC-ANALYZER-046

Given фикстура inventory с топиком stock.reserved
When шаг integrations записал строку
Then kind=broker и broker_protocol=rabbitmq

### AC-ANALYZER-047

Given core отдал token sample-token на внутреннем GET
When analyzer клонирует
Then GIT_ASKPASS печатает sample-token, в окружении analyzer нет DAAS_TOKEN_ENCRYPTION_KEY
Given token null и DAAS_GIT_DEPLOY_TOKEN пуст
Then clone идёт без кредов

### AC-ANALYZER-048

Given воркер уже подтвердил RabbitMQ и git оборвался по таймауту, attempt равен 1
When обработка ошибки закончилась
Then job status=queued, attempt=2, outbox exchange=daas.retry
Given код GIT_AUTH
Then job status=failed, attempt не вырос, outbox routing_key=dlq.job и sse_event=job.failed

### AC-ANALYZER-049

Given у сервиса есть graph_node kind=database с label old db и интеграция kind=db на этот узел, а также узел checkout db
When structural update повторяет шаг integrations и в ответе только БД checkout
Then узел checkout db остаётся, узел old db удалён, у интеграции на old db target_node_id пустой, интеграция kind=db имени checkout указывает на узел checkout db

### AC-ANALYZER-050

Given воркер уже подтвердил сообщение, attempt равен 1, эмбеддинг вернул вектор длины 768
When обработка ошибки закончилась
Then job status=failed, error_code=EMBEDDING_DIM_MISMATCH, attempt остался 1, outbox routing_key=dlq.job
Given исключение без кода из таблицы errors.md и attempt равен 1
Then job status=queued, error_code=UNHANDLED, attempt равен 2, outbox exchange=daas.retry

### AC-ANALYZER-051

Given core ответил 500 с кодом TOKEN_DECRYPT_FAILED, attempt равен 1, у тенанта токен задан, DAAS_GIT_DEPLOY_TOKEN тоже задан
When analyzer обрабатывает ответ
Then clone не начат, env-токен не использован, job status=queued, error_code=GIT_CREDENTIAL, attempt равен 2
Given core ответил 404
Then clone не начат, job status=failed, error_code=GIT_CREDENTIAL, attempt не вырос

### AC-ANALYZER-052

Given для одной схемы мок возвращает 4 невалидных ответа role ANALYSIS, затем 4 невалидных ответа role FALLBACK
When шаг этой схемы выполняется
Then job failed с кодом LLM_SCHEMA из errors.md, в журнале 4 вызова ANALYSIS и 4 вызова FALLBACK
