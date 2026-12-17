# Документация DaaS

Навигация по комплекту спеки. Язык документов русский, идентификаторы английские.

| Раздел | Зачем |
| --- | --- |
| [PROJECT_STATE.md](PROJECT_STATE.md) | фаза, режим моделей, срез |
| [process.md](process.md) | кто пишет спеку, как передавать работу |
| [engineering-standards.md](engineering-standards.md) | слои, DoD, модели, лимит агентов |
| [decisions-log.md](decisions-log.md) | журнал решений |
| [delivery-plan.md](delivery-plan.md) | срезы от MVP до демо |
| [backlog.md](backlog.md) | задачи, волны, model_tier |
| [glossary.md](glossary.md) | термины |
| [ci.md](ci.md) | GitHub Actions и spec.lock |
| [specs/system-spec.md](specs/system-spec.md) | контекст и потоки |
| [contracts/openapi/daas-core.yaml](contracts/openapi/daas-core.yaml) | HTTP core |
| [contracts/asyncapi/daas-rabbitmq.yaml](contracts/asyncapi/daas-rabbitmq.yaml) | очереди |
| [contracts/events.md](contracts/events.md) | строки outbox и SSE |
| [contracts/llm/README.md](contracts/llm/README.md) | схемы ответов модели |
| [contracts/mcp-tools.md](contracts/mcp-tools.md) | инструменты MCP |
| [data/postgres.md](data/postgres.md) | таблицы |
| [data/qdrant.md](data/qdrant.md) | индекс |
| [config/env.md](config/env.md) | переменные окружения |
| [acceptance/](acceptance/) | критерии AC по сервисам и e2e |
| [testing/test-plan.md](testing/test-plan.md) | план приёмки тега spec-v1.0 |
| [testing/traceability.md](testing/traceability.md) | матрица AC, задача, тест |
| [adr/](adr/) | решения с обоснованием |
| [analyzer/prompts/](analyzer/prompts/) | промпты шагов |
| [analyzer/skills/](analyzer/skills/) | встроенные скиллы анализатора |
| [tracker.md](tracker.md) | метки и issues |
| [../mocks/README.md](../mocks/README.md) | деревья llm-mock, llm-bridge, ci-emulator |
| [../demo-services/README.md](../demo-services/README.md) | демо A, B, C |

Спеки репозиториев: [specs/daas-core/](specs/daas-core/), [specs/daas-analyzer/](specs/daas-analyzer/), [specs/daas-frontend/](specs/daas-frontend/), [specs/daas-ci-runner/](specs/daas-ci-runner/), [specs/daas-mcp/](specs/daas-mcp/), [specs/llm-bridge/bot-guide.md](specs/llm-bridge/bot-guide.md), [specs/daas-infra/](specs/daas-infra/).

До тега `spec-v1.0` исходники моков и демо не пишутся. Пути каталогов и деревья файлов уже зафиксированы, чтобы задача после тега не выбирала другое место.
