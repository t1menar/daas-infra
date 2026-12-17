# Схемы ответов LLM

Draft 2020-12. Имя схемы в `response_format.json_schema.name` совпадает с именем файла без суффикса.

| Шаг или вызов | Схема | Пример |
| --- | --- | --- |
| 1. Карта проекта | [project_map.schema.json](project_map.schema.json) | [examples/project_map.json](examples/project_map.json) |
| 2. Модули | [modules.schema.json](modules.schema.json) | [examples/modules.json](examples/modules.json) |
| 3. API | [api.schema.json](api.schema.json) | [examples/api.json](examples/api.json) |
| 4. Интеграции и БД | [integrations.schema.json](integrations.schema.json) | [examples/integrations.json](examples/integrations.json) |
| 5. Документация | [documentation.schema.json](documentation.schema.json) | [examples/documentation.json](examples/documentation.json) |
| 6. Чанки | [chunks.schema.json](chunks.schema.json) | [examples/chunks.json](examples/chunks.json) |
| Triage | [triage.schema.json](triage.schema.json) | [examples/triage.json](examples/triage.json) |
| Minimal-edit | [minimal_edit.schema.json](minimal_edit.schema.json) | [examples/minimal_edit.json](examples/minimal_edit.json) |
| Диагност | [diagnostic.schema.json](diagnostic.schema.json) | [examples/diagnostic.json](examples/diagnostic.json) |

Пустой план чанков валиден и включает детерминированную нарезку, [ADR-0032](../../adr/0032-chunk-step-offsets.md).

Проверка примера:

```bash
python3 -c 'import json,sys; from jsonschema import Draft202012Validator; s=json.load(open(sys.argv[1])); e=json.load(open(sys.argv[2])); Draft202012Validator(s).validate(e)' \
  docs/contracts/llm/project_map.schema.json docs/contracts/llm/examples/project_map.json
```
