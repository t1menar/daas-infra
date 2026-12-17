# T-INFRA-002
- status: done
- spec: spec-v1.1
- pr: https://github.com/t1menar/daas-infra/pull/89
- sha: 3f6f467ef6320df5f7dec9037d9742d3287f78d6
- ac: AC-INFRA-002, AC-INFRA-005, AC-INFRA-006, AC-INFRA-014, AC-INFRA-016, AC-INFRA-018, AC-INFRA-019, AC-INFRA-021
- сделано: профиль test в compose.yaml и процесс llm-mock поверх стенда T-INFRA-001. Мок отдает фикстуру по имени схемы и ключу X-Daas-Fixture-Key, принимает скрипт /__mock/script и режимы X-Daas-Mock-Error, считает детерминированный вектор 1024. llm-bridge и ci-emulator в этом срезе отвечают на /healthz, их протоколы остаются задачами T-INFRA-004 и T-INFRA-006. Sha демо совпадают с init-shas.txt.
- тесты: ruff и mypy чистые. pytest мока, контракта и интеграции: 69 тестов, покрытие строк модулей llm-mock 93% при пороге 80%. docker compose -p daas --profile test config успешен. e2e профиля test: сервисы отвечают в сети daas, healthz демо A, B и C отдает ok. init-demo-repos.sh совпадает с init-shas.txt. check_docs.py, check_fixture_refs.py, render_backlog.py --check и test_doc_checks.py зеленые. Образ llm-mock собран для linux/amd64 и linux/arm64.
