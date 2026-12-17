# Ошибки анализатора

Код пишется в `job.error_code`. HTTP наружу analyzer не отдаёт, кроме health.

| Код | Когда |
| --- | --- |
| `GIT_CLONE` | clone или ls-remote завершился ненулевым кодом |
| `GIT_CREDENTIAL` | GET git-credential вернул не 200 |
| `GIT_BRANCH_NOT_FOUND` | ветки нет в ls-remote |
| `GIT_AUTH` | хост отверг креды |
| `LLM_AUTH` | 401 или 403, без fallback |
| `LLM_SCHEMA` | схема не прошла повторы |
| `LLM_TRANSPORT` | fallback тоже исчерпал транспорт |
| `STEP_TOKEN_CEILING` | шаг превысил свой потолок |
| `TOKEN_BUDGET_EXCEEDED` | job превысил 1 000 000 или бюджет диагноста |
| `EMBEDDING_FAILED` | embeddings после 3 попыток |
| `EMBEDDING_DIM_MISMATCH` | длина вектора не 1024 |
| `EMBEDDING_SOURCE_MISMATCH` | источник не совпал с коллекцией |
| `INDEX_COUNT_MISMATCH` | сверка полной переиндексации |
| `INDEX_ALIAS_MOVED` | алиас сменился в середине job |
| `SOURCE_REF_MISSING` | файла из source_ref нет |
| `UNHANDLED` | исключение без кода из этой таблицы |
| `RUSSIAN_RATIO` | доля кириллицы ниже 0.5 |
| `JOB_STALE` | ставит reaper core, analyzer только перестаёт писать heartbeat |
| `MIGRATIONS_MISSING` | нет schema_migrations, процесс выходит |

## Ошибка воркера после раннего ack

Брокер сообщение уже подтвердил. Воркер сам пишет Postgres и outbox. Классификация:

| Класс | Коды | job.status | attempt | outbox | SSE |
| --- | --- | --- | --- | --- | --- |
| временная | обрыв git и таймаут, в том числе с кодом `GIT_CLONE`, `GIT_CREDENTIAL` при 500, таймауте или обрыве GET, `LLM_TRANSPORT`, `EMBEDDING_FAILED`, 408, 429, 500, 502, 503, 504 после своих повторов LLM, недоступен Qdrant, исключение без кода из этой таблицы (`UNHANDLED`) | `queued`, если attempt был меньше 5 | `+1` | `daas.retry`, пауза по номеру попытки | `job.queued` |
| постоянная | `GIT_AUTH`, `GIT_BRANCH_NOT_FOUND`, `GIT_CREDENTIAL` при 404, `GIT_CLONE` после исчерпания deepen или иной ненулевой git без таймаута и обрыва, `LLM_AUTH`, `LLM_SCHEMA`, `TOKEN_BUDGET_EXCEEDED`, `STEP_TOKEN_CEILING`, `RUSSIAN_RATIO`, `EMBEDDING_DIM_MISMATCH`, `EMBEDDING_SOURCE_MISMATCH`, `INDEX_COUNT_MISMATCH`, `INDEX_ALIAS_MOVED`, `SOURCE_REF_MISSING` | `failed` сразу | не растёт | `daas.dlx` / `dlq.job` | `job.failed` |
| пятая временная | та же временная, attempt уже 5 | `failed`, код прежний | остаётся 5 | `daas.dlx` / `dlq.job` | `job.failed` |
| отмена | статус уже `cancelled` в начале | без изменений | без изменений | нет | нет |

Код, которого нет в этой таблице, обрабатывается как временный `UNHANDLED`. `JOB_STALE` пишет reaper core, не воркер. `MIGRATIONS_MISSING` завершает процесс до очереди. Reaper по-прежнему ловит процесс, который умер после ack и не записал эту таблицу.

## Доля кириллицы

Взять `body_md`, вырезать блоки между ``` и ```. Среди оставшихся символов, которые являются буквами Unicode, посчитать долю кириллицы (блок 0400-04FF). Если букв меньше 20, проверку пропустить. Иначе доля обязана быть не меньше 0.5.

## Ключ

Нормализация ключа: [../../adr/0033-api-key-normalization.md](../../adr/0033-api-key-normalization.md).

AC: AC-ANALYZER-004, AC-ANALYZER-005, AC-ANALYZER-007, AC-ANALYZER-008, AC-ANALYZER-021, AC-ANALYZER-048, AC-ANALYZER-050, AC-ANALYZER-051, AC-ANALYZER-052.
