# Ошибки daas-core

Тело и заголовок `X-Trace-Id` на каждом ответе, включая ошибку. Карта кодов:

| Код | HTTP | Когда |
| --- | --- | --- |
| `VALIDATION_ERROR` | 400 | тело или query не проходят схему OpenAPI |
| `TENANT_NOT_FOUND` | 404 | нет тенанта или он удалён |
| `SERVICE_NOT_FOUND` | 404 | нет сервиса или `deleted_at` задан |
| `SECTION_NOT_FOUND` | 404 | нет slug |
| `JOB_NOT_FOUND` | 404 | нет job |
| `STUB_NOT_FOUND` | 404 | узел не stub |
| `DLQ_NOT_FOUND` | 404 | нет строки DLQ |
| `CONFLICT` | 409 | имя тенанта или сервиса занято, алиас занят в этом тенанте (`details.field=aliases`), либо уже есть активный job того же kind |
| `EVENT_ID_EXPIRED` | 409 | `Last-Event-ID` старше хранения |
| `SERVICE_NOT_READY` | 409 | целевая ветка ещё пустая |
| `BRANCH_MISMATCH` | 409 | CI прислал не целевую ветку |
| `JOB_NOT_RETRYABLE` | 409 | retry не из `failed` |
| `JOB_NOT_CANCELLABLE` | 409 | cancel не из `batching` или `queued` |
| `DIFF_TOO_LARGE` | 413 | gzip больше `DAAS_UPDATE_DIFF_MAX_COMPRESSED_BYTES` |
| `NOT_READY` | 503 | readyz |
| `TOKEN_DECRYPT_FAILED` | 500 | ни текущий, ни предыдущий ключ не открыл ciphertext |
| `INTERNAL` | 500 | всё прочее |

`details.field` заполняется для `VALIDATION_ERROR`, если ошибка в одном поле.

Доменные ошибки - значения `internal/platform/httpx.Error` с полем `Code`. Use case возвращает их, а не `fmt.Errorf` с русским текстом без кода.
