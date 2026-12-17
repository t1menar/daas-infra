# Демо-сервисы A, B и C

Каталог `daas-infra/demo-services`. Это маленькие репозитории, которые анализатор клонирует по `file://` или по URL стенда `https://demo.local/...`. На профиле `test` они лежат на диске, core хранит `repo_url` вида `file:///demo/a-checkout`.

Ожидаемый граф после инициализации:

```mermaid
flowchart LR
  checkout[checkout tenant shop]
  inventory[inventory tenant shop]
  billing[billing tenant payments]
  pg1[(checkout db)]
  pg2[(inventory db)]
  stub[fraud-detector не инициализирован]
  checkout -->|HTTP| inventory
  checkout -->|gRPC| billing
  checkout --- pg1
  inventory --- pg2
  inventory -->|topic stock.reserved| billing
  billing -->|HTTP| stub
```

| Сервис | Тенант | Репозиторий |
| --- | --- | --- |
| checkout, это A | shop | [service-a.md](service-a.md) |
| inventory, это B | shop | [service-b.md](service-b.md) |
| billing, это C | payments | [service-c.md](service-c.md) |

Межтенантное ребро - checkout в shop вызывает billing в payments. Узел billing при выбранном shop имеет `foreign=true`.

В корне каждого демо-репозитория файл `daas-meta.json`:

```json
{"archived": false, "last_commit_at": "2026-12-01T00:00:00Z"}
```

Хост URL `file://` заставляет analyzer читать этот файл и не ходить в GitHub API, [ADR-0020](../../adr/0020-archived-and-last-commit.md).

AC: AC-INFRA-012, AC-E2E-001, AC-E2E-002, AC-E2E-003.
