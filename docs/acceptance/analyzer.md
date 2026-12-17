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

Given ответ documentation с долей кириллицы среди букв вне кода 0.2 и в тексте больше 20 букв
When валидация шага
Then ошибка RUSSIAN_RATIO и раздел не записан

### AC-ANALYZER-005

Given source_ref на missing.go, которого нет в клоне
When валидация
Then SOURCE_REF_MISSING и транзакция документации откатилась

### AC-ANALYZER-006

Given сумма токенов шагов достигла 1000000
When следующий вызов модели собирается стартовать
Then job failed с TOKEN_BUDGET_EXCEEDED, последний успешный job_step на месте

### AC-ANALYZER-007

Given мок на ANALYSIS отвечает 429 три раза, затем FALLBACK отвечает валидной схемой
When шаг project_map
Then job_step succeeded и в журнале есть вызов модели FALLBACK

### AC-ANALYZER-008

Given провайдер отвечает 401
When шаг стартует
Then код LLM_AUTH и модели FALLBACK в журнале нет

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

Given heartbeat старше 90 секунд и attempt равен 1
When reaper сработал
Then job снова queued, attempt равен 2, в outbox новое сообщение

### AC-ANALYZER-019

Given диагност вернул JSON примера diagnostic
When job завершился
Then diagnose_report в GET job равен этому JSON и body_md разделов не изменился

### AC-ANALYZER-020

Given публичный GitHub-репозиторий с archived=true и доступный API
When init дошёл до git
Then service.archived=true и archived_known=true
Given API ответил 403
Then archived_known=false и init не падает по этой причине
Given file:// демо с daas-meta.json
Then дата берётся из файла, HTTP к api.github.com нет

### AC-ANALYZER-021

Given ключ в env равен `Bearer sample-key` с пробелами по краям
When клиент ставит заголовок
Then Authorization равен `Bearer sample-key` без второго Bearer

### AC-ANALYZER-022

Given update упал после triage
When job стал failed
Then last_documented_sha прежний, в DLQ есть конверт, паспорт по-прежнему отдаёт старый sha
