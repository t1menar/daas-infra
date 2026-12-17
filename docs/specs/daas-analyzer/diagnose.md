# Агент-диагност

Job `diagnose`. Бюджет `DAAS_DIAGNOSE_TOKEN_BUDGET` = 200000. Раундов не больше `DAAS_DIAGNOSE_MAX_ROUNDS` = 8.

Каждый раунд:

1. Модель ANALYSIS получает системный промпт [../../analyzer/prompts/diagnose.md](../../analyzer/prompts/diagnose.md) и список инструментов MCP по именам.
2. Если модель просит инструмент, analyzer вызывает core по HTTP `DAAS_MCP_CORE_BASE_URL` тем же путём, что описан в [../../contracts/mcp-tools.md](../../contracts/mcp-tools.md). Пишущие пути не вызываются.
3. Если модель вернула JSON по схеме `diagnostic` без запроса инструмента, раунд последний.

Успех пишет `job.diagnose_report` равным JSON схемы `diagnostic`, `job_step` не создаёт, `body_md` не меняет. `GET /api/v1/ops/jobs/{id}` отдаёт это поле. Провал оставляет `diagnose_report` пустым и пишет `error_code`.

Диагност не пушит git и не меняет разделы. `suggested_fix_ru` остаётся текстом. Этот job minimal-edit не запускает. Правку вносит человек новым коммитом в целевой репозиторий.

AC: AC-ANALYZER-019.
