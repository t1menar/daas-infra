# Шифрование deploy-токена

Пакет `internal/platform/crypto`. Алгоритм: [../../adr/0014-deploy-token-encryption.md](../../adr/0014-deploy-token-encryption.md).

Функции:

- `Encrypt(tenantID uuid, plaintext string) (ciphertext string, version int, error)`
- `Decrypt(tenantID uuid, ciphertext string, version int) (string, error)`

`Encrypt` всегда пишет `deploy_token_key_version=1` и префикс формата `v1:`. Nonce 12 байт из `crypto/rand`. AAD - 16 байт UUID. Префикс не кодирует версию ключа.

`Decrypt` проверяет, что префикс ровно `v1:`. Ключ выбирается по аргументу `version`: 1 текущий, 0 предыдущий. Если версия 1 не расшифровалась и предыдущий ключ задан, вызывающий повторяет `Decrypt` с версией 0. Нет ключа нужной версии - ошибка `TOKEN_KEY_MISSING`. Наружу клиенту API она не отдаётся.

Ленивая ротация: успешная расшифровка версией 0 в том же запросе `GET /internal/tenants/{id}/git-credential` переписывает ciphertext и ставит `deploy_token_key_version=1`. Публичный API токен не возвращает.

Тест: шифрование и расшифровка круг, отказ при подмене байта tag, отказ при чужом tenant id в AAD, ротация со старого ключа.

AC: AC-CORE-005.
