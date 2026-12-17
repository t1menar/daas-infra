# Моки стенда

`llm-mock` реализован. `llm-bridge` и `ci-emulator` в профиле test отвечают на `/healthz`, их протоколы остаются задачами T-INFRA-004 и T-INFRA-006. Другое дерево каталогов не заводится.

| Каталог | Спека | Задача |
| --- | --- | --- |
| `mocks/llm-mock` | [docs/specs/mocks/llm-mock.md](../docs/specs/mocks/llm-mock.md) | T-INFRA-002 |
| `mocks/llm-bridge` | [docs/specs/llm-bridge/overview.md](../docs/specs/llm-bridge/overview.md) | T-INFRA-004 |
| `mocks/ci-emulator` | [docs/specs/mocks/ci-emulator.md](../docs/specs/mocks/ci-emulator.md) | T-INFRA-006 |

Все три процесса входят в compose-профиль `test`. Инструкция бота моста: [docs/specs/llm-bridge/bot-guide.md](../docs/specs/llm-bridge/bot-guide.md).
