# ci-emulator

Процесс профиля `test` на порту `8092`. Сейчас отвечает `GET /healthz` телом `{"status":"ok"}`.

`POST /emulate/push` описан в [docs/specs/mocks/ci-emulator.md](../../docs/specs/mocks/ci-emulator.md). Его реализует задача T-INFRA-006.

Адрес задает `DAAS_CI_EMULATOR_ADDR`, по умолчанию `:8092`. Логи - JSON в stdout, поля `ts`, `level`, `service`, `msg`.
