# Фикстура алиасов

Набор для тестов резолвера. Это не граф демо A, B и C: те сервисы связываются отпечатками. Строки ниже загружает тест `AC-CORE-033`, `AC-CORE-034`, `AC-CORE-035`, `AC-CORE-036`.

| Тенант | Сервис | Алиас |
| --- | --- | --- |
| shop | checkout | pay-api |
| shop | inventory | inventory |
| payments | billing | pay-api |
| payments | billing | fraud-api |
| payments | billing | ledger |
| audit | reporter | ledger |

Вызовы:

- `shop/inventory`, `target_alias=pay-api` попадает в `shop/checkout`, хотя `pay-api` есть и у billing.
- `shop/inventory`, `target_alias=fraud-api` попадает в `payments/billing`: в shop такого алиаса нет, во всех тенантах он один.
- `shop/inventory`, `target_alias=ledger` даёт stub `alias:ledger`, `ambiguous=true`, кандидаты `payments/billing` и `audit/reporter`, `confidence=medium`.

Повторная регистрация `pay-api` в shop отклоняется `409`. Регистрация `pay-api` в новом тенанте `ops` проходит.
