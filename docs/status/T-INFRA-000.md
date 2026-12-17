# T-INFRA-000
- status: in_progress
- spec: spec-v1.0
- pr: https://github.com/t1menar/daas-infra/pull/83
- sha:
- ac: AC-INFRA-004, AC-INFRA-020
- сделано: workflow docs.yml и локальные скрипты проверяют OpenAPI, AsyncAPI, JSON Schema Draft 2020-12, DDL на PostgreSQL 16, Mermaid, ссылки, секреты, файлы .env и фикстуры. README описывает запуск, структуру репозитория и слои, со ссылками на docs/contracts и docs/ci.md.
- тесты: scripts/test_doc_checks.py, 17 тестов, все зелёные. Негативные случаи ловятся: битая ссылка, длинное тире, невалидная схема, лишний .env, заполненный ключ, end_line больше числа строк, отсутствующий путь фикстуры. Локально зелёные check_docs.py, render_backlog.py --check, check_fixture_refs.py, redocly lint, asyncapi validate, DDL postgres 16 и diff init-shas.
