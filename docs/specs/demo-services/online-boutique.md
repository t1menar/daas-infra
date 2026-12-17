# Google Online Boutique

Список рёбер снят с `https://github.com/GoogleCloudPlatform/microservices-demo`, тег `v0.10.7`, коммит `5b608cb1dfe317d05e4f1bb8c99b7618452fde87`. Обязательный e2e этот репозиторий не клонирует и в него не коммитит. У каждого сервиса свой каталог `demo-services/boutique/{имя}`, `repo_url` равен `file:///demo/boutique/{имя}`, `repo_path` пустой. Ключ фикстуры мока равен имени сервиса.

Регистрируются 10 сервисов, `loadgenerator` не регистрируется.

| Сервис | Язык | Исходящие вызовы, которые e2e обязан найти |
| --- | --- | --- |
| frontend | Go | gRPC к cart, productcatalog, currency, recommendation, ad, checkout, shipping |
| checkoutservice | Go | gRPC к cart, productcatalog, currency, shipping, payment, email |
| recommendationservice | Python | gRPC к productcatalog |
| cartservice | C# | Redis, узел БД `redis` |
| productcatalogservice | Go | нет исходящих |
| currencyservice | Node.js | нет исходящих |
| paymentservice | Node.js | нет исходящих |
| shippingservice | Go | нет исходящих |
| emailservice | Python | нет исходящих |
| adservice | Java | нет исходящих |

C# нет в списке tree-sitter. В локальной копии нет `./protos` и `REDIS_ADDR`: связь cart -> redis и входящие gRPC задаёт фикстура мока, не парсер. Уверенность таких рёбер не ниже `medium`.

Все десять сервисов заводятся в один тенант `boutique`. Анализатор клонирует `file:///demo/boutique/{имя}` из `.demo-work`, не публичный GitHub. Профиль compose не поднимает процессы Boutique.

AC: AC-E2E-006.
