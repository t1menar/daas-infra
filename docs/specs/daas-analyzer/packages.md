# Пакеты daas-analyzer

```text
daas-analyzer/
  src/daas_analyzer/main.py
  src/daas_analyzer/config.py
  src/daas_analyzer/log.py
  src/daas_analyzer/domain/errors.py
  src/daas_analyzer/domain/models.py
  src/daas_analyzer/db/repo.py
  src/daas_analyzer/mq/consumer.py
  src/daas_analyzer/git/clone.py
  src/daas_analyzer/llm/client.py
  src/daas_analyzer/llm/embed.py
  src/daas_analyzer/parsers/treesitter.py
  src/daas_analyzer/parsers/contracts.py
  src/daas_analyzer/pipelines/init.py
  src/daas_analyzer/pipelines/steps/project_map.py
  src/daas_analyzer/pipelines/steps/modules.py
  src/daas_analyzer/pipelines/steps/api.py
  src/daas_analyzer/pipelines/steps/integrations.py
  src/daas_analyzer/pipelines/steps/documentation.py
  src/daas_analyzer/pipelines/steps/chunks.py
  src/daas_analyzer/pipelines/update.py
  src/daas_analyzer/pipelines/diagnose.py
  src/daas_analyzer/indexing/qdrant.py
  src/daas_analyzer/prompts/*.md
  src/daas_analyzer/skills/*.md
  tests/
  testdata/project_map.json
  requirements.in
  requirements.lock
  ruff.toml
  Dockerfile
  README.md
```

`ruff.toml`: target `py312`, line length 100, select `E,F,I,UP,B`. `mypy` с `disallow_untyped_defs`. Тесты pytest.

Доменные модели не импортируют `asyncpg`, `httpx` и клиент Qdrant.

Dockerfile до смены пользователя выполняет `git config --system --add safe.directory '*'`. Иначе git 2.35.2 и новее отказывает clone `file:///demo/...` с bind mount чужого uid как dubious ownership. Smoke профиля test клонирует `/demo/a-checkout` и ждёт код 0.
