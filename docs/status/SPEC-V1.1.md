# SPEC-V1.1
- status: in_progress
- spec: spec-v1.1
- pr: https://github.com/t1menar/daas-infra/pull/85
- sha:
- ac: AC-CIRUNNER-012
- сделано: ответы на вопросы QA к spec-v1.0 (PR #84). Пропуски номеров AC-ANALYZER-039, AC-ANALYZER-045, AC-FRONTEND-032, AC-INFRA-015 и AC-INFRA-017 помечены строками «изъят» без заголовка. Добавлен AC-CIRUNNER-012 на workflow CI раннера. В разделе 12 engineering-standards зафиксированы задача-владелец, область префикса AC и поле ac_owner. В ADR-0043 записано правило OOM для AC-CORE-039. Severity дефекта пишется строкой в теле issue. check_traceability.py переведён на spec-v1.1 и 208 AC: без тега сверяет рабочее дерево и предупреждает, отсутствие AC-CIRUNNER-012 в backlog.yaml тоже предупреждение. Журнал решений дополнен строками spec-v1.1. docs/PROJECT_STATE.md, docs/backlog.md и docs/backlog.yaml не менялись.
- тесты: локально зелёные redocly lint обоих OpenAPI, asyncapi validate, DDL на PostgreSQL 16, check_docs.py, render_backlog.py --check, check_fixture_refs.py, diff init-shas, test_doc_checks.py (17 тестов) и check_traceability.py. У трассировки два предупреждения и код 0: тега spec-v1.1 ещё нет, AC-CIRUNNER-012 ещё нет в backlog.yaml.
