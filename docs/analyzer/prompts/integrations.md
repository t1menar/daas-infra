# Шаг integrations

- Роль: ANALYSIS
- Схема: [../../contracts/llm/integrations.schema.json](../../contracts/llm/integrations.schema.json)
- Потолок: 150000
- Пример: [../../contracts/llm/examples/integrations.json](../../contracts/llm/examples/integrations.json)
- Скиллы: [../skills/confidence.md](../skills/confidence.md), [../skills/no-secrets.md](../skills/no-secrets.md)

## Вход

Результат шага api, факты вызовов клиентов, env-имена без значений, SQL-строки с именем базы.

## Правила

- `fingerprint` для HTTP - `host:port` без схемы. Для gRPC - имя сервиса `package.Service`. Для брокера - имя топика. Для БД - имя базы.
- `confidence_hint=high`, только если есть контракт или хост буквально совпал с именем сервиса из входа. Иначе `low`. `medium` модель не ставит: его ставит резолвер при совпадении отпечатка.
- `description_ru` объясняет, зачем связь, одним предложением.
- `key_env` содержит только имя и русское описание. Значение из репозитория в описание не попадает.
