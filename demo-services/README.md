# Демо-сервисы

Деревья ниже и фикстуры мока входят в спеку, чтобы e2e на моке собирал граф. Код процесса llm-mock по-прежнему пишется после тега `spec-v1.0`. Каталоги `.git` здесь нет: его создаёт `scripts/init-demo-repos.sh` в копии `.demo-work`.

| Каталог | Сервис | Тенант | Спека |
| --- | --- | --- | --- |
| `demo-services/a-checkout` | checkout | shop | [docs/specs/demo-services/service-a.md](../docs/specs/demo-services/service-a.md) |
| `demo-services/b-inventory` | inventory | shop | [docs/specs/demo-services/service-b.md](../docs/specs/demo-services/service-b.md) |
| `demo-services/c-billing` | billing | payments | [docs/specs/demo-services/service-c.md](../docs/specs/demo-services/service-c.md) |
| `demo-services/fraud-detector` | fraud-detector | payments | [docs/specs/demo-services/service-c.md](../docs/specs/demo-services/service-c.md) |
| `demo-services/boutique/{имя}` | десять сервисов Boutique | boutique | [docs/specs/demo-services/online-boutique.md](../docs/specs/demo-services/online-boutique.md) |
| `demo-services/load/svc-01` .. `svc-10` | нагрузка приёма коммитов | load | [docs/acceptance/e2e.md](../docs/acceptance/e2e.md) |

Общий граф и `repo_url`: [docs/specs/demo-services/overview.md](../docs/specs/demo-services/overview.md).
