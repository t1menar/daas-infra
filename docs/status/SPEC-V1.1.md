# SPEC-V1.1
- status: in_progress
- spec: spec-v1.1
- pr: https://github.com/t1menar/daas-infra/pull/85
- sha:
- ac: AC-CIRUNNER-012
- сделано: ответы на вопросы QA к spec-v1.0 (PR #84) и правки по ревью тестируемости. Пропуски номеров помечены строками «изъят». Добавлен AC-CIRUNNER-012: job lint, job unit с порогом 80% statements пакетов internal, job сборки образа linux/amd64 и linux/arm64. Если тег spec-v1.1 есть, а spec_commit в матрице нет, check_traceability.py предупреждает и сверяет acceptance с тегом. Несовпадение заданного spec_commit с тегом - ошибка. Шаг CI отличает отсутствие тега на origin от сбоя fetch. docs/PROJECT_STATE.md, docs/backlog.md и docs/backlog.yaml не менялись.
- открыто: убрать BACKLOG_DEFERRED в scripts/check_traceability.py, когда Разработчик добавит AC-CIRUNNER-012 в T-CI-000 в backlog.yaml.
- тесты: локально check_traceability.py без тега и с локальным тегом spec-v1.1 на HEAD, оба с кодом 0. Локальный тег не пушится. Плюс остальные проверки job contracts.
