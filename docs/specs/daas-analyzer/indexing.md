# Индексация

Писатель Qdrant. Алгоритм id, векторов и алиаса: [../../data/qdrant.md](../../data/qdrant.md).

Сообщение `job.index` относится к job `kind=index`. Его создаёт analyzer в той же транзакции, что и чанки.

## Старт коллекции

Если алиаса `docs_active` нет, индексатор создаёт физическую коллекцию под `embedding_source` сообщения (`docs_bge_m3_1024` или `docs_det_v1_1024`), payload-индексы и алиас, затем пишет точки. Это не `full_rebuild` и не ошибка.

## Частичное сообщение

`full_rebuild=false`. Для каждого upsert: прочитать `doc_chunk`. Если payload точки уже содержит тот же `content_hash`, эмбеддинг не считать. Иначе посчитать dense и sparse, upsert точки.

Для каждого delete: удалить точку и не трогать остальные.

Источник эмбеддинга сообщения:

- provider `real` -> `bge_m3`;
- provider `mock` -> `det_v1`;
- provider `bridge` и `DAAS_BRIDGE_EMBEDDING_MODE=remote` -> `bge_m3`;
- provider `bridge` и `DAAS_BRIDGE_EMBEDDING_MODE=deterministic` -> `det_v1`.

Если источник сообщения не равен источнику коллекции за алиасом, точки не пишутся, job `failed` с `EMBEDDING_SOURCE_MISMATCH`, сообщение не подтверждается успехом.

После успешной пачки analyzer вставляет SSE `index.completed` и ставит job index `succeeded`.

## Полная переиндексация

`full_rebuild=true`. Шаги алиаса из документа Qdrant. Перед первой записью прочитать имя физической коллекции, на которую смотрит алиас, и до конца job писать в это имя, не в алиас. Если к моменту сверки алиас указывает на другую коллекцию, job `failed` с `INDEX_ALIAS_MOVED`, точки новой коллекции этого job удаляются вместе с ней, если job её создал и алиас на неё не переключился. Повтор делает админ через retry.

AC: AC-ANALYZER-012, AC-ANALYZER-013, AC-ANALYZER-014, AC-ANALYZER-015, AC-ANALYZER-016.
