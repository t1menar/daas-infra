# Приёмка daas-mcp

### AC-MCP-001

Given MCP поднят без заголовка Authorization
When клиент SDK открывает Streamable HTTP на /mcp
Then соединение установлено и список инструментов содержит ровно семь имён

### AC-MCP-002

Given core search отдаёт exact-попадание
When вызван search_docs
Then ответ содержит match_type exact и тот же service_id

### AC-MCP-003

Given паспорт сервиса
When вызван get_service
Then ответ совпадает с GET passport

### AC-MCP-004

Given раздел overview
When вызван get_section
Then body_md совпадает с GET раздела

### AC-MCP-005

Given список операций
When вызван get_api
Then число элементов совпадает с GET api-operations

### AC-MCP-006

Given интеграции сервиса
When вызван get_dependencies
Then элементы совпадают с GET integrations

### AC-MCP-007

Given граф
When вызван get_graph
Then nodes и edges совпадают с GET graph

### AC-MCP-008

Given цепочка checkout, inventory, billing глубины 2
When impact_analysis depth 3
Then в ответе есть inventory и billing, distance не больше 3, truncated=false

### AC-MCP-009

Given любой инструмент
When смотрят журнал HTTP-клиента MCP за вызов
Then нет методов кроме GET и одного POST на /api/v1/search

### AC-MCP-010

Given применён `scripts/seed_mcp_star.sql`: фиксированные uuid, тенант star, сервис center и 201 сервис n-001..n-201, у каждого соседа integration kind=http, target_alias=center, target_service_id=center. Мок и фикстуры n-* не используются
When impact_analysis центра с depth 1
Then truncated=true и в items не больше 200 узлов

### AC-MCP-011

Given репозиторий daas-mcp
When смотрят workflow CI
Then есть lint, unit с порогом 80 процентов и образ linux/amd64 и linux/arm64
