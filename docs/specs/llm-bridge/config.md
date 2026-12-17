# Конфиг llm-bridge

| Переменная | Дефолт |
| --- | --- |
| `DAAS_BRIDGE_DIR` | `/bridge` |
| `DAAS_BRIDGE_POLL_MS` | `500` |
| `DAAS_BRIDGE_HTTP_ADDR` | `:8091` |
| `DAAS_LLM_BRIDGE_TIMEOUT_SEC` | `900` |
| `DAAS_BRIDGE_EMBEDDING_MODE` | `deterministic` |
| `DAAS_LLM_BASE_URL` | нужен только при `remote` |
| `DAAS_LLM_API_KEY` | нужен только при `remote` |
| `DAAS_LLM_MODEL_EMBEDDING` | `timeweb/bge-m3` |
| `DAAS_EMBEDDING_DIM` | `1024` |

При `remote` и пустом ключе процесс не стартует: лог `CONFIG_INVALID`.
