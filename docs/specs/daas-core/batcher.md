# Приём обновлений и батчер

Пакет `internal/ci`. Параметры: [../../adr/0013-idempotency-and-batching.md](../../adr/0013-idempotency-and-batching.md), порог diff: [../../adr/0021-diff-size-full-reanalysis.md](../../adr/0021-diff-size-full-reanalysis.md).

## LastDocumentedSha

`GET /api/v1/ci/services/{id}/last-documented-sha`.

- Сервис удалён или не найден: `SERVICE_NOT_FOUND`.
- `target_branch` пустой: `SERVICE_NOT_READY`.
- Иначе 200, `sha` равен `last_documented_sha` или null.

## AcceptUpdate

`POST /api/v1/ci/services/{id}/updates`.

1. Ветка тела обязана равняться `service.target_branch`, иначе `BRANCH_MISMATCH`.
2. `sha` - 40 hex-символов. Если пара `(service_id, sha)` уже есть в `job_commit`, вернуть 202 с тем job и `idempotent_replay=true`.
3. Длина `diff_gzip_base64` после base64-декода больше `DAAS_UPDATE_DIFF_MAX_COMPRESSED_BYTES`: `413 DIFF_TOO_LARGE`, job не создавать.
4. Распаковать gzip в потоке с лимитом `DAAS_UPDATE_DIFF_MAX_UNCOMPRESSED_BYTES`. Превышение лимита не рвёт запрос: `force_full_reanalysis=true`, diff в базу не кладётся.
5. Если распакованный размер больше `DAAS_UPDATE_DIFF_MAX_BYTES` или число файлов больше `DAAS_UPDATE_DIFF_MAX_FILES`, `force_full_reanalysis=true`.
6. Выбор job в транзакции с блокировкой сервиса:
   - есть job `update` в `batching`: дописать sha, сдвинуть `head_sha`, поставить `last_input_at=now()`;
   - иначе создать новый job `batching` с `last_input_at=now()`.
7. Diff не склеивается. Runner каждый раз шлёт полный diff от `last_documented_sha` до нового head, поэтому `diff_gzip` заменяется целиком байтами последнего gzip. Если этот POST или любой предыдущий в том же job выставил `force_full_reanalysis`, флаг остаётся true и `diff_gzip` становится NULL. Файлы: `INSERT` в `job_file` с `ON CONFLICT (job_id, path) DO UPDATE SET status, old_path`. Последний статус пути побеждает. На закрытии окна порог пересчитывается по сохранённому `diff_gzip` и числу строк `job_file`. Поле `committed_at` валидируется как дата и в базу не пишется.
8. Ответ 202, `status=batching`, если это не replay.

Пример первого POST и ответа:

```json
{"sha": "0123456789abcdef0123456789abcdef01234567", "branch": "main", "files": [{"path": "README.md", "status": "modified"}], "diff_gzip_base64": "H4sIAAAAAAACA8tIzcnJBwCGphA2BQAAAA=="}
```

```json
{"job_id": "00000000-0000-4000-8000-0000000000b1", "status": "batching", "idempotent_replay": false, "force_full_reanalysis": false}
```

Поле `diff_gzip_base64` в примере - gzip байт `hello` с mtime 0, не секрет. Схема: `UpdateRequest` и `UpdateAccepted` в [OpenAPI](../../contracts/openapi/daas-core.yaml).

## Закрытие окна

Цикл раз в 1 с:

- `last_input_at` старше `DAAS_UPDATE_BATCH_WINDOW_SEC`, или
- `created_at` старше `DAAS_UPDATE_BATCH_MAX_WAIT_SEC`, или
- число `job_commit` достигло `DAAS_UPDATE_BATCH_MAX_COMMITS` ещё в момент POST (окно закрывается в той же транзакции POST).

Действие: статус `queued`, `base_sha` копируется из текущего `last_documented_sha`, outbox `job.update` и SSE `job.queued`. Если активного update другого job нет, это разрешено индексом. Если другой update ещё `queued`, `running` или `waiting_llm`, этот job остаётся `batching` до их завершения, даже если окно вышло. Проверка повторяется на следующем тике.

AC: AC-CORE-006, AC-CORE-007, AC-CORE-008, AC-CORE-009, AC-CORE-010, AC-CORE-011, AC-CORE-030, AC-CORE-056, AC-CORE-057, AC-CORE-058, AC-CORE-059.
