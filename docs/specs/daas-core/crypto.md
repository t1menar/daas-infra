# Шифрование deploy-токена

Пакет `internal/platform/crypto`. Алгоритм: [../../adr/0014-deploy-token-encryption.md](../../adr/0014-deploy-token-encryption.md).

Функции:

- `Encrypt(tenantID uuid, plaintext string) (ciphertext string, version int, error)`
- `Decrypt(tenantID uuid, ciphertext string, version int) (string, error)`

`Encrypt` всегда пишет `deploy_token_key_version=1` и префикс формата `v1:`. Nonce 12 байт из `crypto/rand`. AAD - 16 байт UUID. Префикс не кодирует версию ключа.

`Decrypt` проверяет, что префикс ровно `v1:`. Аргумент `version` 1 берёт текущий ключ, 0 берёт предыдущий. Нет ключа нужной версии - ошибка `TOKEN_KEY_MISSING`. Наружу клиенту API она не отдаётся.

`GET /internal/tenants/{id}/git-credential` вызывает `Decrypt` с версией из колонки. Если колонка `1` и текущий ключ открыл ciphertext, предыдущий ключ не вызывается и строка не переписывается. Если текущий ключ не открыл и `DAAS_TOKEN_ENCRYPTION_KEY_PREVIOUS` задан, тот же запрос вызывает `Decrypt` предыдущим ключом. Успех предыдущим ключом в этой транзакции переписывает ciphertext текущим ключом и оставляет `deploy_token_key_version=1`. Ротация колонку в `0` не переводит. Если не открыл ни текущий, ни предыдущий ключ, ответ `500`, код `TOKEN_DECRYPT_FAILED`. Строка в базе не меняется. Публичный API токен не возвращает, лог не содержит token и ciphertext.

Тест: шифрование и расшифровка круг, отказ при подмене байта tag, отказ при чужом tenant id в AAD, ротация со старого ключа.

AC: AC-CORE-005.
