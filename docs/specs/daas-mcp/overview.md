# daas-mcp

Python 3.12, пакет `mcp` не ниже 1.9, транспорт Streamable HTTP на пути `/mcp`. Снаружи Nginx отдаёт `/mcp/`.

Авторизации нет. Инструменты только читают. Запись в core запрещена списком методов клиента: разрешены GET и POST только на путь `/api/v1/search`.

## Дерево

```text
daas-mcp/
  src/daas_mcp/main.py
  src/daas_mcp/config.py
  src/daas_mcp/core_client.py
  src/daas_mcp/tools/search_docs.py
  src/daas_mcp/tools/get_service.py
  src/daas_mcp/tools/get_section.py
  src/daas_mcp/tools/get_api.py
  src/daas_mcp/tools/get_dependencies.py
  src/daas_mcp/tools/get_graph.py
  src/daas_mcp/tools/impact_analysis.py
  src/daas_mcp/schemas/*.json
  tests/
  Dockerfile
  README.md
```

Каждый инструмент - функция, которую регистрирует SDK. Схемы входа и выхода: [../../contracts/mcp-tools.md](../../contracts/mcp-tools.md).

Клиент core передаёт `X-Trace-Id`. Ошибку core с кодом из тела отдаёт инструменту как текст `code: message`, исключение не маскируется успехом.

Покрытие 80% lines `daas_mcp`. Тесты поднимают фейковый HTTP core.

AC: AC-MCP-001, AC-MCP-002, AC-MCP-003, AC-MCP-004, AC-MCP-005, AC-MCP-006, AC-MCP-007, AC-MCP-008, AC-MCP-009.
