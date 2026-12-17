# Инициализация

Сообщение `job.init`. Воркер: [../../adr/0028-rabbit-ack-and-reaper.md](../../adr/0028-rabbit-ack-and-reaper.md).

## Подготовка git

1. Если job `cancelled`, выйти без ошибки.
2. Выбрать креды: ciphertext тенанта, иначе `DAAS_GIT_DEPLOY_TOKEN`, иначе без кредов. Токен передаётся скриптом `GIT_ASKPASS`, который читает переменную окружения дочернего процесса и печатает её в stdout. URL не содержит токен.
3. `git ls-remote --symref`. При `target_branch_source=default` и пустой ветке записать имя ветки из HEAD. Source не менять.
4. Shallow clone этой ветки в каталог `/tmp/daas/{job_id}`. Каталог удаляется в `finally`.
5. Дата коммита и archived: [../../adr/0020-archived-and-last-commit.md](../../adr/0020-archived-and-last-commit.md).
6. `staleness` по `DAAS_STALE_AFTER_DAYS`.

Ошибка clone: шаг не начинается, job `failed`, код `GIT_CLONE`. Sha документации не меняется, потому что его ещё нет.

## Шаги

Порядок фиксирован. Следующий шаг не начинается, пока предыдущий не `succeeded`.

| Код | Промпт | Схема | Потолок токенов |
| --- | --- | --- | --- |
| `project_map` | [../../analyzer/prompts/project-map.md](../../analyzer/prompts/project-map.md) | `project_map` | 80000 |
| `modules` | [../../analyzer/prompts/modules.md](../../analyzer/prompts/modules.md) | `modules` | 120000 |
| `api` | [../../analyzer/prompts/api.md](../../analyzer/prompts/api.md) | `api` | 150000 |
| `integrations` | [../../analyzer/prompts/integrations.md](../../analyzer/prompts/integrations.md) | `integrations` | 150000 |
| `documentation` | [../../analyzer/prompts/documentation.md](../../analyzer/prompts/documentation.md) | `documentation` | 350000 |
| `chunks` | [../../analyzer/prompts/chunks.md](../../analyzer/prompts/chunks.md) | `chunks` | 100000 |

Общий потолок job: `DAAS_INIT_TOKEN_BUDGET` = 1000000.

Если `job_step` уже `succeeded` и `input_hash` равен SHA-256 канонического входа шага, LLM не вызывается.

`input_hash` шага включает sha коммита и имя схемы. Смена коммита при реанализе инвалидирует чекпоинт.

После успешной схемы воркер пишет таблицы:

- `project_map` обновляет description, если оно было пустым, и stack (delete auto stack отсутствует: stack переписывается целиком, он всегда auto);
- `modules` не имеют отдельной таблицы: JSON чекпоинта достаточен, в паспорт не дублируется;
- `api` пишет `api_operation` и сырой текст контракта в `api_contract`, если файл распарсился;
- `integrations` пишет fingerprints, databases, brokers, key_env auto и integrations. `confidence` берётся из `confidence_hint` ответа. Резолвер затем применяет таблицу [ADR-0030](../../adr/0030-confidence-ui-mapping.md) и не поднимает `low` до `high` только из-за того, что цель нашлась;
- `documentation` пишет разделы и версии `source=init`, проверяет кириллицу и файлы, см. [errors.md](errors.md). Синтаксис Mermaid анализатор не отклоняет: блок сохраняется как есть, ошибку парсера показывает UI;
- `chunks` режет текст по [../../adr/0032-chunk-step-offsets.md](../../adr/0032-chunk-step-offsets.md), пишет `doc_chunk`, job `kind=index` и брокерную строку `job.index`.

В конце успешного шестого шага, в той же транзакции: `last_documented_sha` = HEAD, job init `succeeded`, SSE `job.succeeded`, и job `kind=resolve` со строкой `job.resolve`, если активного resolve нет. Если активный resolve есть, ему ставится `rerun_requested=true`.

Полный реанализ использует этот же пайплайн. Версии разделов получают `source=reanalyze`. Старые разделы, которых нет в новом ответе, удаляются вместе с чанками.

AC: AC-ANALYZER-001, AC-ANALYZER-002, AC-ANALYZER-003, AC-ANALYZER-004, AC-ANALYZER-005, AC-ANALYZER-006, AC-ANALYZER-020.
