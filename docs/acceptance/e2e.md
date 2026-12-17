# Сквозная приёмка

Стенд: compose с профилем test, `DAAS_LLM_PROVIDER=mock`.

### AC-E2E-001

Given пустые тенанты
When создают shop и payments, заводят checkout, inventory и billing из demo-services и дожидаются job succeeded
Then на графе есть рёбра checkout-inventory HTTP, checkout-billing gRPC, checkout-postgres, inventory-postgres, inventory-billing по топику stock.reserved

### AC-E2E-002

Given выбран тенант shop
When граф открыт
Then узел billing помечен как чужой тенант payments

### AC-E2E-003

Given billing инициализирован, сервиса fraud-detector нет
When граф открыт
Then есть пунктирный узел «не инициализирован» и ребро от billing

### AC-E2E-004

Given заглушка fraud-detector
When регистрируют сервис с тем же http_host и дожидаются resolve
Then заглушка исчезла, ребро ведёт на сервис

### AC-E2E-005

Given документация checkout актуальна на aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
When эмулятор CI шлёт bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb с правкой README, несжатый diff меньше 524288 байт и файлов меньше 80
Then после job раздел изменился и last documented sha равен bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb

### AC-E2E-006

Given тенант boutique и десять сервисов Online Boutique на коммите 5b608cb1dfe317d05e4f1bb8c99b7618452fde87
When init всех завершился
Then есть gRPC-рёбра frontend и checkoutservice к их зависимостям из спеки и узел Redis у cartservice

### AC-E2E-007

Given документация checkout содержит слово заказ
When поиск по тенанту shop с запросом checkout
Then в выдаче есть сервис checkout

### AC-E2E-008

Given граф демо
When MCP impact_analysis для checkout с depth 3
Then в ответе есть inventory и billing

### AC-E2E-009

Given сервис уже инициализирован и провайдер LLM - mock
When на него подряд приходят 100 разных sha через POST updates
Then каждый ответ 202, и в любой момент не больше одного update в статусе running или waiting_llm
