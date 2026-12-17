# Экраны пользователя

Маршруты:

| Путь | Экран |
| --- | --- |
| `/` | граф |
| `/tenants/new` | создать тенант |
| `/services/new` | добавить сервис |
| `/search` | поиск |
| `/admin/...` | админка, см. [admin.md](admin.md) |

## Шапка

Селектор тенантов грузит `GET /api/v1/tenants`. Выбор пишется в `localStorage` ключ `daas.tenantId`. Смена тенанта не фильтрует узлы чужих тенантов с графа: они остаются и получают класс `foreign-tenant` и бейдж с именем тенанта.

## Форма тенанта

Поля: имя, необязательный deploy-токен (input type password). Отправка `POST /tenants`. Токен после успеха из состояния стирается. Ошибка `CONFLICT` показывается под полем имени.

## Форма сервиса

Поля: тенант (из селектора), имя, repo URL, путь монорепо, целевая ветка (пусто значит ветку по умолчанию), команда, описание, алиасы через запятую, повторяемый блок ссылок (title, url, kind), повторяемый блок групп логов (system, selector, description), повторяемый блок env (name, description без значения).

Отправка `POST /tenants/{id}/services`. Ответ 202 переводит на `/?service={id}`.

## Граф

`GET /api/v1/graph?tenant_id=`. Раскладка ELK один раз на каждый новый JSON. Перетаскивание узла не пересчитывает ELK.

Стили:

- ребро `confirmed` сплошное, `assumed` пунктир и подпись «требует проверки»;
- обе стрелки, если `bidirectional`;
- бейдж из ненулевых счётчиков, формат `HTTP 7 · gRPC 3` (разделитель - средняя точка);
- stub с `ambiguous=false`: пунктирная рамка и подпись «не инициализирован»;
- stub с `ambiguous=true`: пунктирная рамка, подпись «неоднозначно» и список кандидатов, у каждого имя сервиса и имя тенанта; цель из списка сама не выбирается;
- `stale`: opacity 0.45 и подпись «документация может быть неактуальна»;
- БД внутри compound-узла сервиса.

Клик по узлу сервиса открывает правую панель. Клик по ребру грузит `GET /graph/pairs/{source}/{target}/integrations` и показывает список: тип, sync или async, направление, метод, эндпоинт, русское описание, ссылка на контракт, ссылка на файл и строки, уверенность.

## Панель узла

Табы: Обзор, Документация, API, Интеграции, Данные, Ссылки, История.

- Обзор: паспорт `GET /passport`.
- Документация: список slug, якоря заголовков, рендер Markdown. Таблицы, цитаты-callout GitHub (`[!NOTE]`, `[!WARNING]`), код, Mermaid. Mermaid прогоняется через `mermaid.parse`. Ошибка парсера показывает текст диаграммы и сообщение, панель не падает.
- API: `GET /api-operations`.
- Интеграции: `GET /services/{id}/integrations`.
- Данные: базы и брокеры из паспорта.
- Ссылки: links и log groups, у manual бейдж «вручную».
- История: версии раздела, сгруппированные по `commit_sha`.

Кросс-ссылка в Markdown на другой slug того же сервиса - относительная ссылка `#slug`.

## Поиск

Поле запроса и кнопка. Тело `POST /search` с `tenant_id` селектора. Exact-строки выше hybrid. Клик открывает сервис на графе.

## SSE

На графе открыт `EventSource` на `/api/v1/events?tenant_id=`. `job.succeeded`, `graph.changed`, `resolver.stub.replaced` перезапрашивают граф. `job.failed` показывает строку статуса у узла. `EVENT_ID_EXPIRED` (если клиент сам восстановил Last-Event-ID и получил 409) делает refetch и открывает поток заново. Хранение id - `sessionStorage` ключ `daas.lastEventId`.

AC: AC-FRONTEND-001, AC-FRONTEND-002, AC-FRONTEND-003, AC-FRONTEND-004, AC-FRONTEND-005, AC-FRONTEND-006, AC-FRONTEND-007, AC-FRONTEND-008, AC-FRONTEND-009, AC-FRONTEND-010, AC-FRONTEND-011, AC-FRONTEND-012, AC-FRONTEND-013, AC-FRONTEND-014, AC-FRONTEND-015, AC-FRONTEND-020, AC-FRONTEND-021, AC-FRONTEND-022.
