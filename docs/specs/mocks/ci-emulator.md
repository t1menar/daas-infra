# Эмулятор CI

Каталог `daas-infra/mocks/ci-emulator`. HTTP-процесс - FastAPI и uvicorn. Решение: [../../adr/0029-ci-emulator-in-infra.md](../../adr/0029-ci-emulator-in-infra.md).

```text
mocks/ci-emulator/
  app.py
  tests/test_emulator.py
  Dockerfile
```

`POST /emulate/push` принимает JSON:

```json
{
  "service_id": "00000000-0000-4000-8000-0000000000a1",
  "sha": "0123456789abcdef0123456789abcdef01234567",
  "base_sha": "abcdefabcdefabcdefabcdefabcdefabcdefabcd",
  "branch": "main",
  "files": [{"path": "README.md", "status": "modified"}],
  "diff_gzip_base64": ""
}
```

Эмулятор проверяет поля тем же набором, что OpenAPI `UpdateRequest`, и шлёт `POST {DAAS_CORE_URL}/api/v1/ci/services/{id}/updates`. Ответ core, включая 202, возвращается клиенту как есть.

Эмулятор не вычисляет archived. Это делает `daas-meta.json` в демо-репозитории.

`DAAS_CI_EMULATOR_ADDR` по умолчанию `:8092`. Наружу порт не публикуется.

AC: AC-INFRA-011.
