# Конфиг daas-infra

Инфраструктура читает переменные Postgres, RabbitMQ и путь моста из [../../config/env.md](../../config/env.md).

Приложения читают свои переменные. Compose передаёт их через `env_file: .env`.

Профиль `test` устанавливает `DAAS_LLM_PROVIDER=mock` для analyzer. Чтобы гонять bridge, оператор меняет значение на `bridge` в `.env` и поднимает тот же профиль. Оба контейнера, mock и bridge, в профиле запущены одновременно.
