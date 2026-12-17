# ADR-0046. Токен git отдаёт core

- Статус: принято
- Дата: 2026-12-17
- Временное: нет
- Требует подтверждения архитектора: нет

## Контекст

Clone делает analyzer. Ключи AES лежат только у core, и у роли `daas_analyzer` нет права менять ciphertext. ADR-0014 раньше описывал чтение токена так, будто clone внутри core.

## Решение

Analyzer не получает `DAAS_TOKEN_ENCRYPTION_KEY`. Перед clone он вызывает `GET http://core:8080/internal/tenants/{tenantId}/git-credential`. Core расшифровывает и при версии ключа 0 переписывает ciphertext. Nginx путь `/internal/` не проксирует.

Пустой `token` означает запасной `DAAS_GIT_DEPLOY_TOKEN` или clone без секрета.

## Альтернативы

- Отдать analyzer оба ключа и право UPDATE на tenant. Тогда секрет шифрования живёт в двух процессах.
- Клонировать в core. Analyzer тогда не владеет git, хотя вся инициализация у него.

## Обоснование

Один процесс умеет расшифровывать. Analyzer получает plaintext только на время clone и не пишет его в логи.

## Последствия

AC-CORE-060 и AC-ANALYZER-047. Публичный OpenAPI описывает путь, но compose его снаружи не открывает.
