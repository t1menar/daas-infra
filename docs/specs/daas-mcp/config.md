# Конфиг daas-mcp

| Переменная | Дефолт |
| --- | --- |
| `DAAS_MCP_HTTP_ADDR` | `:8080` |
| `DAAS_MCP_CORE_BASE_URL` | `http://core:8080` |
| `DAAS_LOG_LEVEL` | `info` |

`GET /healthz` на том же порту, путь не `/mcp`. Readyz проверяет `GET {core}/healthz`.
