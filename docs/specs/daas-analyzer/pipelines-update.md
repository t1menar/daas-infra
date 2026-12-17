# Обновление

Сообщение `job.update` содержит `base_sha`, `head_sha`, список sha и `force_full_reanalysis`.

## Вход

1. Clone целевой ветки на `head_sha`.
2. Если `force_full_reanalysis` или `base_sha` пустой, выполнить пайплайн init и выйти.
3. Иначе собрать список файлов из `job_file`. Если diff в базе нет, посчитать его локально. Клон update использует то же углубление истории, что init: пока нет `base_sha`, до пяти `git fetch --deepen=200`, затем `--unshallow`. Потом `git diff base..head`.

## Triage

Роль FAST, схема `triage`, промпт [../../analyzer/prompts/triage.md](../../analyzer/prompts/triage.md).

| class | Действие |
| --- | --- |
| `cosmetic` | разделы не менять, `last_documented_sha` всё равно становится `head_sha`, индексация не запускается |
| `local` | minimal-edit только `affected_sections` |
| `structural` | minimal-edit перечисленных разделов и повтор шага `integrations`, включая узлы `kind=database` |
| `full_reanalysis` | пайплайн init |

Пустой `affected_sections` при `local` или `structural` - ошибка схемы, контур `LLM_SCHEMA`.

## Minimal-edit

Роль ANALYSIS, схема `minimal_edit`. Промпт получает текущий Markdown перечисленных разделов и diff.

Проверки до транзакции:

- JSON по схеме;
- доля кириллических букв среди букв вне fenced-блоков не меньше 0.5;
- каждый `source_ref.path` существует в клоне;
- `end_line` не больше числа строк файла;
- длина `body_md` не больше 20000.

Неуспех - повтор схемы по [../../adr/0018-llm-retry-timeout-fallback.md](../../adr/0018-llm-retry-timeout-fallback.md).

Успех - одна транзакция из [../../data/postgres.md](../../data/postgres.md): версии `source=update`, замена source_ref, новый sha, чанки только затронутых разделов, job `kind=index` и брокер `job.index`, SSE `doc.section.updated`. Разделы вне списка не читаются и не пишутся.

## Узлы БД при повторном integrations

`structural` повторяет шаг `integrations` и полное правило узлов из [pipelines-init.md](pipelines-init.md): узел сервиса остаётся, узлы БД создаются по ответу, лишние `kind=database` этого сервиса удаляются, `target_node_id` у `kind=db` указывает на узел оставшейся БД. Полный реанализ идёт тем же шагом init.

## Сбой

Сбой не меняет `last_documented_sha`. Класс берётся из [errors.md](errors.md). Временная ошибка возвращает job в `queued` и не пишет DLQ. Постоянная и пятая временная ставят `failed`, outbox `daas.dlx` и SSE `job.failed`. Текст для UI, который собирает фронтенд из паспорта: «актуальна на sha {last_documented_sha}». Если sha ещё null, фраза «документация ещё не построена».

AC: AC-ANALYZER-009, AC-ANALYZER-010, AC-ANALYZER-011, AC-ANALYZER-012, AC-ANALYZER-022, AC-ANALYZER-049.
