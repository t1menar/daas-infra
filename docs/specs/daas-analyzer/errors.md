# Ошибки анализатора

Код пишется в `job.error_code`. HTTP наружу analyzer не отдаёт, кроме health.

| Код | Когда |
| --- | --- |
| `GIT_CLONE` | clone или ls-remote завершился ненулевым кодом |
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
| `RUSSIAN_RATIO` | доля кириллицы ниже 0.5 |
| `JOB_STALE` | ставит reaper core, analyzer только перестаёт писать heartbeat |
| `MIGRATIONS_MISSING` | нет schema_migrations, процесс выходит |

## Доля кириллицы

Взять `body_md`, вырезать блоки между ``` и ```. Среди оставшихся символов, которые являются буквами Unicode, посчитать долю кириллицы (блок 0400-04FF). Если букв меньше 20, проверку пропустить. Иначе доля обязана быть не меньше 0.5.

## Ключ

Нормализация ключа: [../../adr/0033-api-key-normalization.md](../../adr/0033-api-key-normalization.md).

AC: AC-ANALYZER-004, AC-ANALYZER-005, AC-ANALYZER-007, AC-ANALYZER-008, AC-ANALYZER-021.
