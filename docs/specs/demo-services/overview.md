# Демо-сервисы A, B и C

Каталог `daas-infra/demo-services` хранит исходники без `.git`. Хост перед стендом запускает `scripts/init-demo-repos.sh`, и профиль test монтирует `./.demo-work` как `/demo`. На профиле `test` core хранит ровно такие `repo_url`: `file:///demo/a-checkout`, `file:///demo/b-inventory`, `file:///demo/c-billing`. Сервис fraud-detector для AC-E2E-004 регистрируется в тенанте payments с `file:///demo/fraud-detector`. Хост `demo.local` в этом профиле не используется. Процессы `demo-a`, `demo-b` и `demo-c` отвечают на `/healthz` и описаны в [../daas-infra/compose.md](../daas-infra/compose.md).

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

Отдельная фикстура алиасов для резолвера, не для графа A/B/C: [alias-fixtures.md](alias-fixtures.md).

AC: AC-INFRA-012, AC-E2E-001, AC-E2E-002, AC-E2E-003.
