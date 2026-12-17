# Конфиг daas-core

Читает переменные из [../../config/env.md](../../config/env.md):

`DAAS_DATABASE_URL`, `DAAS_MIGRATOR_DATABASE_URL`, `DAAS_RABBITMQ_URL`, `DAAS_QDRANT_URL`, `DAAS_QDRANT_API_KEY`, `DAAS_QDRANT_ALIAS`, `DAAS_TOKEN_ENCRYPTION_KEY`, `DAAS_TOKEN_ENCRYPTION_KEY_PREVIOUS`, `DAAS_CORE_HTTP_ADDR`, `DAAS_LOG_LEVEL`, `DAAS_STALE_AFTER_DAYS`, `DAAS_PROFILE`, `DAAS_CLOCK_NOW`, параметры батчера, diff, SSE, reaper, RRF, impact. Reaper пересчитывает `staleness` этим порогом. `DAAS_CLOCK_NOW` читается только при `DAAS_PROFILE=test`. Analyzer пишет те же колонки при подготовке git и читает тот же env.

Ключ шифрования декодится из base64 в 32 байта на старте. Иначе выход 1 и лог `CONFIG_INVALID`.

Секреты в лог не попадают. DSN логируется без пароля: схема, хост, имя базы, пользователь.
