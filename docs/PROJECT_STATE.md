# Состояние проекта

Эти файлы правят Аналитик, Разработчик, Тестировщик и, для раздела режима моделей, оркестратор TwoAndEight. Cloud agent их не меняет. Первый PR со спекой создаёт этот файл.

## Фаза

Фаза: разработка.

Тег: [spec-v1.1](https://github.com/t1menar/daas-infra/tree/spec-v1.1)
Коммит тега: `d7f6d5f42efe3c87972eedfd7292d527f94e3192`
Объект тега: `9343542db94396941d89a11cb5f603ce9ca2bb2a`

Спека: `spec-v1.1`. PR: https://github.com/t1menar/daas-infra/pull/85

AC: 208. По сервисам: core 67, analyzer 50, frontend 34, ci-runner 12, mcp 11, infra 20, e2e 14.

Правило владения AC введено: у каждого AC одна задача-владелец, [engineering-standards.md](engineering-standards.md), раздел 12.

Issues бэклога: 76, номера #3-#78. Соответствие TASK-ID и номера лежит в поле `issue` файла [backlog.yaml](backlog.yaml) и в колонке Issue файла [backlog.md](backlog.md).

## Кто что делает

| Роль | Сейчас |
| --- | --- |
| Аналитик | спека утверждена, дальше только отдельный тег |
| Разработчик | S0 (волны 0-1) и волны 2-3 (S1) завершены; идёт волна 4 (S1): в работе T-CORE-003 (#18) и T-AN-002 (#19), далее T-CORE-004 (#17) и T-AN-004 (#20) |
| Тестировщик | не больше 2 агентов, проверяет AC после реализации |
| Архитектор TwoAndEight | утвердил спеку, режим моделей grok-4.7-temporary |

## Режим моделей

- mode: `grok-4.7-temporary`
- с: 2026-12-17 03:52
- кто включил: оркестратор TwoAndEight
- причина: кредиты Claude исчерпаны
- фактическая модель новых и продолженных cloud agents T1-T4: `grok-4.7`, параметры `{"reasoning_effort":"xhigh","context":"500k"}`
- `model_tier` не меняется и после отмены режима снова выбирает базовую матрицу Claude
- порог 90% из ADR-0037 не отменён: если TwoAndEight запишет долю от 90%, новые запуски останавливаются. Сейчас такая остановка не записана
- отмена режима только отдельным сообщением TwoAndEight

Строку mode обновляет только TwoAndEight и сообщает передачей с `priority: true`.

## Срез

Текущий срез: S0 CI, затем вертикальный MVP (S1, волны 2-9). Порядок: [delivery-plan.md](delivery-plan.md), [backlog.md](backlog.md#s1-вертикальный-mvp).

Первые issues для старта, в порядке зависимостей:

1. Волна 0, зависимостей нет:
   - [#3](https://github.com/t1menar/daas-infra/issues/3) T-INFRA-000, t1menar/daas-infra
   - [#4](https://github.com/t1menar/daas-infra/issues/4) T-CORE-000, t1menar/daas-core
   - [#5](https://github.com/t1menar/daas-infra/issues/5) T-AN-000, t1menar/daas-analyzer
   - [#6](https://github.com/t1menar/daas-infra/issues/6) T-FE-000, t1menar/daas-frontend
2. Волна 1, после волны 0:
   - [#7](https://github.com/t1menar/daas-infra/issues/7) T-CI-000, t1menar/daas-ci-runner
   - [#8](https://github.com/t1menar/daas-infra/issues/8) T-MCP-000, t1menar/daas-mcp
3. Первые issues вертикального MVP, волна 2, после T-CI-000 и T-MCP-000:
   - [#9](https://github.com/t1menar/daas-infra/issues/9) T-INFRA-001, t1menar/daas-infra
   - [#10](https://github.com/t1menar/daas-infra/issues/10) T-CORE-001, t1menar/daas-core
   - [#11](https://github.com/t1menar/daas-infra/issues/11) T-AN-001, t1menar/daas-analyzer
   - [#12](https://github.com/t1menar/daas-infra/issues/12) T-FE-001, t1menar/daas-frontend

Срока нет. Задачи после MVP не отменены.

## Ход волн

Волна 3 этапа S1 завершена. Все 4 задачи смёржены, issues #13-#16 закрыты.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-INFRA-002 | [#13](https://github.com/t1menar/daas-infra/issues/13) | https://github.com/t1menar/daas-infra/pull/89 | `7d9d905721db46b335baaa8d2779d2250e1b8b4f` |
| T-CORE-002 | [#14](https://github.com/t1menar/daas-infra/issues/14) | https://github.com/t1menar/daas-core/pull/3 | `ed8f4622974c2a6e4e5e0805b5d24524c65c47a7` |
| T-CORE-010 | [#15](https://github.com/t1menar/daas-infra/issues/15) | https://github.com/t1menar/daas-core/pull/4 | `6afe70c7b8c3e410101c8979227df1c9d9d9e1cd` |
| T-AN-003 | [#16](https://github.com/t1menar/daas-infra/issues/16) | https://github.com/t1menar/daas-analyzer/pull/3 | `a7e2263e3f31ab5c89cefa8eb86ec8a91f206f7c` |

Текущая активная волна: волна 4 этапа S1.

- В работе: [#18](https://github.com/t1menar/daas-infra/issues/18) T-CORE-003, [#19](https://github.com/t1menar/daas-infra/issues/19) T-AN-002.
- Далее в волне 4: [#17](https://github.com/t1menar/daas-infra/issues/17) T-CORE-004, [#20](https://github.com/t1menar/daas-infra/issues/20) T-AN-004.

## Параллелизм

Не больше 3-4 cloud agents одновременно. У тестировщика не больше 2. Причина - согласованность изменений.

## Эскалации моделей

| Дата | Задача | Было | Стало | Ссылки |
| --- | --- | --- | --- | --- |
| | | | | |

## Открытые вопросы

Противоречия дизайна закрыты ADR.

- Тестировщик вписывает `spec_commit` в матрицу [testing/traceability.yaml](testing/traceability.yaml).
- PR с исправлением fetch тега в CI: https://github.com/t1menar/daas-infra/pull/86

## PR и issues

PR спеки: https://github.com/t1menar/daas-infra/pull/1

PR spec-v1.1: https://github.com/t1menar/daas-infra/pull/85

Канонические issues задач: #3-#78. Issue #2 не задача бэклога: пробная проверка прав, токен не может его закрыть. Issues #79, #80, #81 и #82 повторяют T-E2E-001, T-E2E-002, T-E2E-003 и T-E2E-004. Канонические номера этих задач: #74, #75, #76 и #77.

Метки GitHub не созданы и на issues не повешены: токен integration не имеет права на labels и на правку issue. Команды меток лежат в [tracker.md](tracker.md).
