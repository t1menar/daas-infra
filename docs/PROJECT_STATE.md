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
| Разработчик | S0 (волны 0-1) и S1 (волны 2-9) завершены, закрыто 39 из 76 задач; стартует волна 10 (S2): T-CORE-013 (#41), T-CORE-014 (#42), T-CI-001 (#43) и T-AN-014 (#44) |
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

Текущий срез: S2, обновления (волны 10-12). S0 (волны 0-1) и S1 (волны 2-9) закрыты. Порядок: [delivery-plan.md](delivery-plan.md), [backlog.md](backlog.md#s2-обновления-и-ci-runner).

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

Волна 4 этапа S1 завершена. Все 4 задачи смёржены, issues #17-#20 закрыты.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-CORE-004 | [#17](https://github.com/t1menar/daas-infra/issues/17) | https://github.com/t1menar/daas-core/pull/6 | `d9c9407621cb35954f417da13455c38e07b8c95f` |
| T-CORE-003 | [#18](https://github.com/t1menar/daas-infra/issues/18) | https://github.com/t1menar/daas-core/pull/5 | `2a521da8a7cab9283b8228b42a8ba7124fac31bf` |
| T-AN-002 | [#19](https://github.com/t1menar/daas-infra/issues/19) | https://github.com/t1menar/daas-analyzer/pull/4 | `29969559ca1a9dc179c1ff7e4b406bcf2c5ff4e1` |
| T-AN-004 | [#20](https://github.com/t1menar/daas-infra/issues/20) | https://github.com/t1menar/daas-analyzer/pull/5 | `aaa0e7d549c37b5d4235a63fcfaaae731224bd84` |

Волна 5 этапа S1 завершена. Все 4 задачи смёржены, issues #21-#24 закрыты.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-CORE-005 | [#21](https://github.com/t1menar/daas-infra/issues/21) | https://github.com/t1menar/daas-core/pull/7 | `70f90a8adb14c149fc3535fd2b721a4c78213297` |
| T-CORE-011 | [#22](https://github.com/t1menar/daas-infra/issues/22) | https://github.com/t1menar/daas-core/pull/8 | `85a610263ba2c0e6659865ffbb10feb08af026a4` |
| T-AN-005 | [#23](https://github.com/t1menar/daas-infra/issues/23) | https://github.com/t1menar/daas-analyzer/pull/6 | `e505af396abfbc5cded83b1a60b172dc2a1ade17` |
| T-AN-006 | [#24](https://github.com/t1menar/daas-infra/issues/24) | https://github.com/t1menar/daas-analyzer/pull/7 | `ba67bebaf3f328fb5a014ee4e8e2dfa4a3e7725a` |

Десять AC задач-владельцев в статусе `passed`: AC-CORE-003, AC-CORE-004, AC-CORE-031, AC-CORE-036, AC-CORE-042, AC-CORE-043, AC-CORE-027, AC-CORE-047, AC-ANALYZER-001, AC-ANALYZER-002. AC-ANALYZER-003 переведён в `passed` волной 7, владелец T-AN-009.

Волна 6 этапа S1 завершена. Все 4 задачи смёржены, issues #25-#28 закрыты.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-AN-007 | [#25](https://github.com/t1menar/daas-infra/issues/25) | https://github.com/t1menar/daas-analyzer/pull/8 | `193967980efc6c0b4561cf8f70c8e0a15c0accba` |
| T-CORE-007 | [#26](https://github.com/t1menar/daas-infra/issues/26) | https://github.com/t1menar/daas-core/pull/10 | `e9c24a0fcbbcc1b65fe4a8575f0509678ae79da6` |
| T-CORE-006 | [#27](https://github.com/t1menar/daas-infra/issues/27) | https://github.com/t1menar/daas-core/pull/9 | `1c907dd19e7a47cd56cf86217cdc9b015db35fd5` |
| T-FE-002 | [#28](https://github.com/t1menar/daas-infra/issues/28) | https://github.com/t1menar/daas-frontend/pull/3 | `0ad56c2068450a7d6e33309d90bc1b84467f2292` |

Семь AC задач-владельцев в статусе `passed`: AC-ANALYZER-037, AC-CORE-013, AC-CORE-012, AC-CORE-040, AC-FRONTEND-001, AC-FRONTEND-002, AC-FRONTEND-024.

Волна 7 этапа S1 завершена. Все 4 задачи смёржены, issues #29-#32 закрыты.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-AN-008 | [#29](https://github.com/t1menar/daas-infra/issues/29) | https://github.com/t1menar/daas-analyzer/pull/9 | `c657c2550940a172913912bdb1b2065851c05d05` |
| T-AN-009 | [#30](https://github.com/t1menar/daas-infra/issues/30) | https://github.com/t1menar/daas-analyzer/pull/10 | `4cdc79eebeaffdb5d4188ebf511708353308953a` |
| T-CORE-008 | [#31](https://github.com/t1menar/daas-infra/issues/31) | https://github.com/t1menar/daas-core/pull/11 | `7c614321c227aae56462b03b44da42e3308a34ed` |
| T-FE-003 | [#32](https://github.com/t1menar/daas-infra/issues/32) | https://github.com/t1menar/daas-frontend/pull/4 | `a6be2c6fa5d22e20f5c27dd287b8ea518bda3428` |

Шесть AC задач-владельцев в статусе `passed`: AC-ANALYZER-038, AC-ANALYZER-003, AC-CORE-014, AC-CORE-015, AC-CORE-049, AC-FRONTEND-003.

Волна 8 этапа S1 завершена. Все 4 задачи смёржены, issues #33, #34, #35 и #60 закрыты. Закрыто 34 из 76 задач.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-AN-010 | [#33](https://github.com/t1menar/daas-infra/issues/33) | https://github.com/t1menar/daas-analyzer/pull/11 | `3be8e584c0357b7c0a2cb612b009a81963a005f0` |
| T-FE-004 | [#35](https://github.com/t1menar/daas-infra/issues/35) | https://github.com/t1menar/daas-frontend/pull/5 | `9233e7cdb991f7c8adc38497feb642fc7ca2b417` |
| T-AN-011 | [#34](https://github.com/t1menar/daas-infra/issues/34) | https://github.com/t1menar/daas-analyzer/pull/12 | `e63b431dd30bf37273ce38218358970f1647d10f` |
| T-CORE-018 | [#60](https://github.com/t1menar/daas-infra/issues/60) | https://github.com/t1menar/daas-core/pull/12 | `71cf2266c952869e666eed857f0444edf7f79a36` |

Двадцать четыре AC задач-владельцев в статусе `passed`: AC-ANALYZER-040, AC-ANALYZER-046, AC-ANALYZER-028, AC-ANALYZER-041, AC-CORE-062, AC-FRONTEND-004, AC-FRONTEND-005, AC-FRONTEND-008, AC-FRONTEND-030, AC-ANALYZER-004, AC-ANALYZER-005, AC-ANALYZER-006, AC-ANALYZER-029, AC-ANALYZER-035, AC-CORE-023, AC-CORE-025, AC-CORE-033, AC-CORE-034, AC-CORE-035, AC-CORE-037, AC-CORE-064, AC-CORE-065, AC-CORE-066, AC-CORE-067.

Волна 9 этапа S1 завершена. Все 4 задачи смёржены, issues #37-#40 закрыты. Этап S1 закрыт: открытых задач S1 в backlog.yaml нет, закрыты 32 из 32. Вместе с S0 это 38 задач. С учётом T-CORE-020 закрыто 39 из 76 задач.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-AN-012 | [#37](https://github.com/t1menar/daas-infra/issues/37) | https://github.com/t1menar/daas-analyzer/pull/13 | `7eec8708a20debb8c39d76bf47509297cf84f51d` |
| T-AN-013 | [#38](https://github.com/t1menar/daas-infra/issues/38) | https://github.com/t1menar/daas-analyzer/pull/14 | `22f0eae04585322e1c3ed8c00017e85e290e9f4c` |
| T-FE-006 | [#39](https://github.com/t1menar/daas-infra/issues/39) | https://github.com/t1menar/daas-frontend/pull/6 | `20e6890d8873a8a05f30f155ffa67adacea0425e` |
| T-FE-008 | [#40](https://github.com/t1menar/daas-infra/issues/40) | https://github.com/t1menar/daas-frontend/pull/7 | `ef6ae0e6b91b5d816a27f32dcd086c371ad844ea` |

Двенадцать AC задач-владельцев в статусе `passed`: AC-ANALYZER-013, AC-ANALYZER-032, AC-ANALYZER-017, AC-ANALYZER-018, AC-ANALYZER-048, AC-ANALYZER-050, AC-ANALYZER-051, AC-FRONTEND-010, AC-FRONTEND-011, AC-FRONTEND-021, AC-FRONTEND-029, AC-FRONTEND-012.

T-CORE-020 из волны 15 этапа S4 выполнен вне очереди по приоритету TwoAndEight. Issue #62 закрыт. В волне 15 открыты T-CORE-019, T-CORE-021 и T-CORE-022.

| Задача | Issue | PR | Коммит мёрджа |
| --- | --- | --- | --- |
| T-CORE-020 | [#62](https://github.com/t1menar/daas-infra/issues/62) | https://github.com/t1menar/daas-core/pull/13 | `a716a9b214149cd1f4b223fe476920e3321c4eb0` |

Четыре AC задачи-владельца в статусе `passed`: AC-CORE-019, AC-CORE-020, AC-CORE-021, AC-CORE-032.

Инфраструктурный багфикс стенда, issue [#96](https://github.com/t1menar/daas-infra/issues/96), в backlog.yaml не входит. PR https://github.com/t1menar/daas-infra/pull/97, коммит мёрджа `5dda44b8788898aea156820dfefc470e249ee0c9`. Фикс стенда: права daas_migrator и пин RabbitMQ 4.4.2.

Текущая активная волна: волна 10 этапа S2.

- Старт: [#41](https://github.com/t1menar/daas-infra/issues/41) T-CORE-013, [#42](https://github.com/t1menar/daas-infra/issues/42) T-CORE-014, [#43](https://github.com/t1menar/daas-infra/issues/43) T-CI-001 и [#44](https://github.com/t1menar/daas-infra/issues/44) T-AN-014.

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
