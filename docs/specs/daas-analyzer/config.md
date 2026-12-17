# Конфиг daas-analyzer

Обязательные переменные и дефолты: [../../config/env.md](../../config/env.md).

На старте:

- `DAAS_EMBEDDING_DIM` обязан быть 1024;
- `DAAS_LLM_PROVIDER` один из `real`, `mock`, `bridge`;
- при `real` ключ после нормализации не пуст и `DAAS_LLM_RPM` больше 0;
- при `mock` базовый URL клиента подменяется на `http://llm-mock:8090/v1`, ключ не нужен, каждый chat шлёт `X-Daas-Model-Role` и `X-Daas-Fixture-Key`;
- `DAAS_GITHUB_API_URL` задаёт базу GitHub API, в тесте это локальный сервер;
- при `bridge` базовый URL подменяется на `http://llm-bridge:8091/v1`.

Таймаут HTTP клиента равен таймауту роли. В bridge все роли используют `DAAS_LLM_BRIDGE_TIMEOUT_SEC`.
