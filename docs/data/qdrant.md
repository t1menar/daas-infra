# Qdrant

Qdrant - перестраиваемый поисковый индекс. Источник истины чанков - таблица `doc_chunk`, см. [postgres.md](postgres.md). Пишет в Qdrant только daas-analyzer. Читает для поиска только daas-core. Решение: [ADR-0004](../adr/0004-qdrant-vector-index.md), [ADR-0010](../adr/0010-outbox-ownership.md).

Образ: `qdrant/qdrant:v1.12.5`.

## Коллекции и алиас

Вектор dense всегда размерности 1024, расстояние Cosine.

| Физическая коллекция | Источник вектора | Когда |
| --- | --- | --- |
| `docs_bge_m3_1024` | модель `timeweb/bge-m3` | `DAAS_LLM_PROVIDER=real` или bridge-режим `remote` |
| `docs_det_v1_1024` | детерминированный алгоритм ниже | `DAAS_LLM_PROVIDER=mock` или bridge-режим `deterministic` |

Алиас чтения и записи текущей поисковой коллекции: `docs_active`.

Правило: в одну физическую коллекцию попадают векторы только одного источника. Поле payload `embedding_source` равно `bge_m3` или `det_v1` и совпадает с коллекцией. Попытка записать другой источник - ошибка `EMBEDDING_SOURCE_MISMATCH`, запись не выполняется. Смена источника требует полной переиндексации в другую коллекцию и переключения алиаса. См. [ADR-0026](../adr/0026-bridge-embeddings.md).

## Идентификатор точки

Идентификатор точки равен `doc_chunk.id`. Алгоритм UUIDv5: [ADR-0015](../adr/0015-chunk-id-format.md).

Пространство имён (константа):

```text
11111111-2222-3333-4444-555555555555
```

Имя для UUIDv5:

```text
{kind}:{service_id}:{stable_key}
```

- документ: `stable_key = {section_id}:{ordinal}`
- код: `stable_key = {path}:{start_line}:{end_line}`

Хеш текста в идентификатор не входит. Смена текста делает upsert той же точки.

## Payload

| Поле | Тип | Индекс |
| --- | --- | --- |
| `org_id` | keyword | payload index |
| `tenant_id` | keyword | payload index |
| `service_id` | keyword | payload index |
| `kind` | keyword `doc` или `code` | payload index |
| `section_id` | keyword, пусто для кода | payload index |
| `section_slug` | keyword | нет |
| `title` | text | нет |
| `path` | keyword | payload index |
| `start_line` | integer | нет |
| `end_line` | integer | нет |
| `commit_sha` | keyword | нет |
| `content_hash` | keyword | нет |
| `embedding_source` | keyword | payload index |
| `service_name` | keyword | payload index |
| `aliases` | keyword[] | payload index |
| `language` | keyword | payload index |
| `text` | text, хранится в payload | нет |

Индексы создаются сразу после создания коллекции, до первой записи.

## Dense

Вектор `dense`, size 1024, distance Cosine.

Детерминированный расчёт (один и тот же в analyzer, llm-mock и llm-bridge):

```text
digest = SHA256(utf8(text))
blocks = пустой список байт
counter = 0
пока байт меньше 1024 * 4:
  blocks += SHA256(digest || uint32be(counter))
  counter += 1
для i от 0 до 1023:
  u = uint32be(blocks[i*4 : i*4+4])
  value[i] = (u / 2^32) * 2 - 1
затем L2-нормализация value
если норма равна 0, вернуть вектор с 1.0 в первой компоненте и 0 в остальных
```

Текст перед хешем не обрезается и не нормализуется, кроме того что вызывающий код уже передал ровно `doc_chunk.text`.

Реальный расчёт: `POST {DAAS_LLM_BASE_URL}/embeddings`, модель `DAAS_LLM_MODEL_EMBEDDING`. Ответ должен содержать ровно 1024 числа. Иначе ошибка `EMBEDDING_DIM_MISMATCH`.

## Sparse

Имя вектора `sparse`. Модель Qdrant `Qdrant/bm25` не используется: разреженный вектор считается локально, чтобы mock и real-поиск имели один контракт.

Алгоритм:

```text
токены = последовательности [A-Za-z0-9_] и кириллицы, нижний регистр
для каждого токена, если длина >= 2:
  index = uint32be(SHA256(utf8(token))[:4]) % 1000003
  вес = 1 + ln(1 + число вхождений токена)
индексы уникализировать суммой весов
```

Это не IDF. IDF появляется на стороне запроса тем же алгоритмом по тексту запроса. Для корпуса в 2000 сервисов RRF с таким sparse достаточен как лексический канал рядом с dense. Отдельный sparse-энкодер модели не подключается: на MacBook 16 ГБ лишний процесс не запускается.

## Гибридный поиск RRF

Параметры по умолчанию: `k=60`, dense limit 40, sparse limit 40, итог 20. Env: `DAAS_RRF_K`, `DAAS_RRF_DENSE_LIMIT`, `DAAS_RRF_SPARSE_LIMIT`, `DAAS_SEARCH_LIMIT`.

Шаги core, метод `search`:

1. Точные совпадения в Postgres, до гибрида. Совпадение без учёта регистра, целое поле равно строке запроса после `trim`:
   - `service.name`
   - `service_alias.alias`
   - `service_key_env.name`
   - `service_link.title`
   - `doc_section.slug`
   Фильтры паспорта применяются до exact и до гибрида, все переданные складываются через AND:
   - `stack` равен `service_stack.name`;
   - `log_selector_prefix` является префиксом `service_log_group.selector`;
   - `database_name` равен `service_database.name`;
   - `broker_name` равен `service_broker_resource.name`;
   - `tenant_id` и `service_ids`, если клиент их передал.
   Пример: `stack=go` и `log_selector_prefix=payments-` оставляет сервисы на Go с группой логов, чей selector начинается с `payments-`. Пустой результат фильтров - пустой `items`, это не ошибка. Каждое точное попадание получает `match_type=exact` и идёт в начало выдачи.
2. Два запроса в коллекцию алиаса `docs_active` с тем же фильтром, что и шаг 1: `org_id` организации по умолчанию, плюс переданные `tenant_id`, `service_ids`, `kinds` и фильтры паспорта:
   - nearest по `dense`, limit `DAAS_RRF_DENSE_LIMIT`;
   - nearest по `sparse`, limit `DAAS_RRF_SPARSE_LIMIT`.
3. RRF. Ранг начинается с 1. Если точка есть только в одном списке, второе слагаемое отсутствует:

```text
score(point) = сумма 1 / (k + rank)
```

4. Сортировка по score по убыванию. Точки, уже попавшие в exact, из списка убираются.
5. Ответ обрезается до `DAAS_SEARCH_LIMIT`. У гибридных элементов `match_type=hybrid`.

Пустой запрос после trim - ошибка `VALIDATION_ERROR`, поиск не выполняется.

## Переиндексация через алиас

Полная переиндексация сервиса или смена источника эмбеддингов:

1. Создать физическую коллекцию `docs_{source}_{1024}_build_{utcStamp}`. `utcStamp` формата `YYYYMMDDHHMMSS`.
2. Создать на ней те же payload-индексы.
3. Записать все активные `doc_chunk` выбранного `embedding_source`.
4. Сверить число точек коллекции с `SELECT count(*) FROM doc_chunk WHERE active AND embedding_source=...`.
5. Если числа равны, `POST /collections/aliases` переключает `docs_active` на новую коллекцию.
6. Старую физическую коллекцию удалить после успешного переключения.
7. Если сверка не сошлась, алиас не переключать, новую коллекцию удалить, job завершить `INDEX_COUNT_MISMATCH`.

Частичное обновление после обычного коммита документации алиас не трогает: upsert и delete точек по id из сообщения `job.index`. Если `content_hash` в payload точки уже равен хешу из сообщения, эмбеддинг не пересчитывается. Если алиаса `docs_active` ещё нет, первая пачка создаёт коллекцию своего источника и вешает на неё алиас.

Сообщение индекса приходит из outbox. Повторная доставка безопасна: upsert по тому же id и тот же хеш - пустая операция, ключ пишется в `consumer_inbox` (`consumer=indexer`).
