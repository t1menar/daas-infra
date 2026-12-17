# llm-bridge

Процесс профиля `test` на порту `8091`. Сейчас отвечает `GET /healthz` телом `{"status":"ok"}`.

Очередь inbox, ожидание ответа и эмбеддинги описаны в [docs/specs/llm-bridge/overview.md](../../docs/specs/llm-bridge/overview.md). Их реализует задача T-INFRA-004.

Адрес задает `DAAS_BRIDGE_HTTP_ADDR`, по умолчанию `:8091`. Логи - JSON в stdout, поля `ts`, `level`, `service`, `msg`.
