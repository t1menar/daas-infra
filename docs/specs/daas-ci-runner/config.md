# Конфиг daas-ci-runner

| Переменная | Дефолт | Обязательна |
| --- | --- | --- |
| `DAAS_CORE_URL` | нет | да |
| `DAAS_SERVICE_ID` | нет | да, UUID |
| `DAAS_TARGET_BRANCH` | пусто | нет |
| `DAAS_LOG_LEVEL` | `info` | нет |

Образ основан на `golang:1.23-alpine` для сборки и `alpine:3.20` для запуска. В рантайме есть `git` и ca-certificates. CI собирает `linux/amd64` и `linux/arm64`. На MacBook M1 Pro процесс работает как `linux/arm64`.
