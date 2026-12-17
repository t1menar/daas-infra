# Шифрование deploy-токена

Пакет `internal/platform/crypto`. Алгоритм: [../../adr/0014-deploy-token-encryption.md](../../adr/0014-deploy-token-encryption.md).

Функции:

- `Encrypt(tenantID uuid, plaintext string) (ciphertext string, version int, error)`
- `Decrypt(tenantID uuid, ciphertext string, version int) (string, error)`

`Encrypt` всегда пишет версию 1 и префикс `v1:`. Nonce 12 байт из `crypto/rand`. AAD - 16 байт UUID.

`Decrypt` снимает префикс `v{n}:`. Версия 1 берёт текущий ключ, версия 0 берёт предыдущий. Нет предыдущего ключа при версии 0 - ошибка `TOKEN_KEY_MISSING`, наружу core её не отдаёт клиенту API: clone получит ошибку job `GIT_AUTH`.

Ленивая ротация: если расшифровка прошла ключом версии 0, вызывающий в catalog сразу пишет новый ciphertext версии 1 в той же операции, где токен понадобился. API токен не возвращает.

Тест: шифрование и расшифровка круг, отказ при подмене байта tag, отказ при чужом tenant id в AAD, ротация со старого ключа.

AC: AC-CORE-005.
