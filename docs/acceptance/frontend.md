# Приёмка daas-frontend

### AC-FRONTEND-001

Given API отдаёт два тенанта
When пользователь открывает шапку
Then в селекторе оба имени, выбранный id записан в localStorage daas.tenantId

### AC-FRONTEND-002

Given форма тенанта
When пользователь вводит имя и отправляет
Then уходит POST /api/v1/tenants, пароль токена не остаётся в DOM после успеха

### AC-FRONTEND-003

Given форма сервиса
When пользователь заполняет ветку, ссылку и группу логов и отправляет
Then POST содержит target_branch, links и log_groups, пустая ветка уходит пустой строкой

### AC-FRONTEND-004

Given ответ графа на 20 узлов
When экран графа открыт
Then ELK вызывается один раз, рёбра ортогональные, повторный drag не вызывает ELK
Given фикстура daas-frontend/src/graph/fixtures/graph-500.json, 500 узлов и 700 рёбер, seed 500
When функцию раскладки вызывают на раннере CI без браузера
Then она возвращает координаты всем 500 узлам быстрее 3000 мс
When тот же JSON открыт в Playwright, viewport 1280 на 720
Then от navigationStart до момента, когда у всех 500 узлов есть ненулевые координаты в DOM, проходит меньше 5 с
When pan на 200 px за 1 с и окно наблюдения 3 с от начала pan
Then PerformanceObserver longtask записал не больше 2 записей. Запись long task короче 50 мс браузер не отдаёт, поэтому ноль записей тоже успех

### AC-FRONTEND-005

Given узел database с parent_id сервиса
When граф нарисован
Then bounding box узла БД целиком внутри bounding box узла сервиса, проверка Playwright boundingBox

### AC-FRONTEND-006

Given узел kind stub
When граф нарисован
Then рамка пунктирная и виден текст «не инициализирован»

### AC-FRONTEND-007

Given ребро ui_state assumed и ребро confirmed
When граф нарисован
Then assumed пунктирное с текстом «требует проверки», confirmed сплошное

### AC-FRONTEND-008

Given badge http=7 и grpc=3
When ребро нарисовано
Then на линии виден текст со счётчиками HTTP и gRPC

### AC-FRONTEND-009

Given клик по ребру
When список загружен
Then видны тип, sync или async, направление, метод, эндпоинт, русское описание, уверенность, ссылка на контракт и ссылка на файл со строками

### AC-FRONTEND-010

Given клик по узлу сервиса
When панель открыта
Then есть табы Обзор, Документация, API, Интеграции, Данные, Ссылки, История

### AC-FRONTEND-011

Given markdown с заголовком, таблицей, цитатой [!NOTE] и кодом
When открыт таб Документация
Then заголовок даёт якорь, таблица, callout и код отображаются

### AC-FRONTEND-012

Given в разделе блок mermaid с синтаксической ошибкой и после него абзац текста
When открыт таб Документация
Then frontend вызывает mermaid.parse до рендера
Then видны исходный текст блока и сообщение об ошибке
Then абзац после блока отображается, панель не падает

### AC-FRONTEND-013

Given выбран shop, узел billing из payments
When граф открыт
Then у узла billing класс foreign-tenant и имя тенанта

### AC-FRONTEND-014

Given узел stale=true
When граф открыт
Then computed opacity узла равна 0.45, виден текст «документация может быть неактуальна», в панели узла то же предупреждение

### AC-FRONTEND-015

Given две версии раздела с разными sha
When открыт таб История
Then группы идут по sha, новая сверху

### AC-FRONTEND-016

Given job failed
When открыта карточка job в админке
Then кнопка retry видна и шлёт POST retry, у succeeded кнопки retry нет

### AC-FRONTEND-017

Given открытая строка DLQ
When пользователь жмёт discard
Then уходит POST discard

### AC-FRONTEND-018

Given список заглушек
When пользователь выбирает сервис и жмёт связать
Then уходит POST /ops/stubs/{id}/link с service_id

### AC-FRONTEND-019

Given форма правки сервиса
When сохраняются новые manual-ссылки
Then PATCH содержит links и не содержит body_md

### AC-FRONTEND-020

Given открыт граф и приходит SSE job.succeeded, graph.changed или resolver.stub.replaced
When событие получено
Then повторный GET graph уходит не позже 2 с и страница не перезагружается целиком

### AC-FRONTEND-021

Given экран графа вне админки
When пользователь смотрит документацию
Then на экране нет поля редактирования markdown

### AC-FRONTEND-022

Given узел stub с ambiguous=true и кандидатами billing/payments и reporter/audit
When граф нарисован
Then рамка пунктирная, виден текст «неоднозначно», видны оба имени сервиса и оба имени тенанта, ни один кандидат не подставлен целью ребра

### AC-FRONTEND-023

Given exact-попадание и hybrid-попадание
When открыт экран /search и отправлен запрос
Then exact выше hybrid, клик по строке открывает сервис на графе

### AC-FRONTEND-024

Given API ответил 409 CONFLICT на имя тенанта
When форма тенанта показала ошибку
Then текст error.message виден под полем имени

### AC-FRONTEND-025

Given экран /admin/tenants/:id
When вводят новый токен и сохраняют
Then PATCH содержит deploy_token
When включают «стереть токен»
Then PATCH содержит clear_deploy_token=true
When удаляют тенант
Then уходит DELETE

### AC-FRONTEND-026

Given карточка сервиса в админке
When один клик удаления
Then DELETE не уходит
When второй клик не позже 5 с
Then уходит DELETE

### AC-FRONTEND-027

Given job batching
When открыта карточка
Then кнопка cancel видна, retry скрыта
Given job running
Then cancel скрыта
Given job failed
Then видны retry, reanalyze и diagnose

### AC-FRONTEND-028

Given SSE job.failed и last_documented_sha равен 0123456789abcdef0123456789abcdef01234567
When граф показывает статус
Then видна строка «актуальна на sha 0123456789abcdef0123456789abcdef01234567»
Given sha ещё null
Then видна строка «документация ещё не построена»

### AC-FRONTEND-029

Given Last-Event-ID протух и сервер ответил 409 EVENT_ID_EXPIRED
When клиент обработал ответ
Then граф запрошен заново и EventSource открыт без этого Last-Event-ID

### AC-FRONTEND-030

Given ребро bidirectional=true
When оно нарисовано
Then на линии две стрелки, по одной в каждый конец

### AC-FRONTEND-031

Given ссылка source=manual
When открыт таб Ссылки
Then у неё бейдж «вручную»

AC-FRONTEND-032: изъят. Номер пропущен при нумерации, критерия с этим номером не было, номер не переиспользуется.

### AC-FRONTEND-033

Given markdown со ссылкой #overview
When открыт таб Документация
Then клик прокручивает к якорю slug overview

### AC-FRONTEND-034

Given репозиторий daas-frontend
When смотрят workflow CI
Then есть lint, unit и образ linux/amd64 и linux/arm64

### AC-FRONTEND-035

Given собран каркас
When открыт маршрут /
Then страница отвечает 200 и нет необработанного исключения в консоли на пустом графе
