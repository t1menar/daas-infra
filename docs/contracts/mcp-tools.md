# Инструменты MCP

Транспорт Streamable HTTP, путь `/mcp`. Описания ниже - контракт входа и выхода. JSON Schema лежат рядом в [mcp/](mcp/).

Общие правила:

- лишние поля входа отклоняются текстом `VALIDATION_ERROR`;
- неизвестный id даёт текст `SERVICE_NOT_FOUND` или `SECTION_NOT_FOUND`, не пустой успех;
- инструмент не вызывает DELETE, PATCH и POST, кроме `POST /api/v1/search`.

## search_docs

Вход: `query` (string, 1..500), необязательные `tenant_id`, `service_ids` (массив UUID), `kinds` (`doc` или `code`), `stack`, `log_selector_prefix`, `database_name`, `broker_name`, `limit` (1..50, дефолт 20). Поля совпадают с `SearchRequest` в OpenAPI. Одиночного `service_id` нет.

Выход: `{ "items": [ { "match_type", "score", "service_id", "service_name", "kind", "title", "snippet", "section_slug", "path" } ] }`.

Вызов: `POST /api/v1/search`.

## get_service

Вход: `service_id` UUID.

Выход: объект паспорта, как `GET /api/v1/services/{id}/passport`.

## get_section

Вход: `service_id`, `slug`.

Выход: объект раздела, как `GET /sections/{slug}`.

## get_api

Вход: `service_id`.

Выход: `{ "items": [ операции ] }`, как `GET /api-operations`.

## get_dependencies

Вход: `service_id`.

Выход: `{ "items": [ интеграции ] }`, как `GET /integrations`.

## get_graph

Вход: необязательный `tenant_id`.

Выход: `{ "nodes", "edges" }`, как `GET /api/v1/graph`.

## impact_analysis

Вход: `service_id`, необязательный `depth` 1..5, дефолт 3.

Выход: объект `Impact` из OpenAPI. Глубина и лимит: [../adr/0034-impact-analysis-bfs.md](../adr/0034-impact-analysis-bfs.md).

Вызов: `GET /api/v1/services/{id}/impact`.

## Пример search_docs

Вход:

```json
{"query": "checkout", "limit": 5}
```

Выход:

```json
{"items": [{"match_type": "exact", "score": 1, "service_id": "00000000-0000-4000-8000-0000000000a1", "service_name": "checkout", "kind": "doc", "title": "checkout", "snippet": "checkout", "section_slug": null, "path": null}]}
```
