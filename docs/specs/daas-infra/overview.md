# daas-infra

Compose на MacBook arm64. Кода продукта здесь нет, кроме моков, моста, демо-сервисов и скрипта issues.

Профили:

| Профиль | Сервисы |
| --- | --- |
| без профиля | postgres, qdrant, rabbitmq, nginx, core, analyzer, frontend, mcp |
| `test` | плюс llm-mock, llm-bridge, ci-emulator, demo-a, demo-b, demo-c |
| `boutique` | плюс подключение внешнего репозитория Online Boutique, см. [../demo-services/online-boutique.md](../demo-services/online-boutique.md) |

Образы сервисов собираются из соседних репозиториев. Пути к ним задаются build context в compose и в README: `../daas-core`, `../daas-analyzer`, `../daas-frontend`, `../daas-ci-runner`, `../daas-mcp`. Пока тега спеки нет, эти каталоги пустые, compose их не собирает. Задача T-INFRA-001 описывает только инфраструктурные образы. Сборка приложений входит в каркас каждого сервиса.

Сеть одна: `daas`. Порт наружу у Nginx `8080:80` и у RabbitMQ management `15672:15672`. Остальные порты только внутри сети.

Секреты подставляются из `.env`, который не коммитится. В репозитории лежит `.env.example`.
