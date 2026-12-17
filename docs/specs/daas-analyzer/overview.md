# daas-analyzer

Python 3.12. Инициализация, обновление, эмбеддинги, запись Qdrant, диагност.

Слои: [../../engineering-standards.md](../../engineering-standards.md). Дерево: [packages.md](packages.md). Ошибки шагов: [errors.md](errors.md).

## Поток процесса

Процесс не публикует HTTP наружу, кроме `GET /healthz` и `GET /readyz` на порту `8093` внутри сети compose. Nginx его не проксирует.

На старте проверяет, что таблица `schema_migrations` есть. Иначе выход с `MIGRATIONS_MISSING`.

Поднимает потребителей очередей и фоновый heartbeat. LLM-вызовы ограничены семафором `DAAS_LLM_MAX_CONCURRENCY`.

## Слои

```text
mq handler -> pipeline use case -> repository / llm client / git / qdrant
```

Промпты читаются с диска пакета `daas_analyzer/prompts` и побайтно совпадают с [../../analyzer/prompts/](../../analyzer/prompts/). Тест `test_prompts_match_spec` сравнивает файлы.

## Покрытие

80% lines пакета `daas_analyzer`, каталоги `prompts` и `skills` не входят в знаменатель.
