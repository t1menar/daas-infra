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
Given фикстура на 500 узлов без браузера
When вызывают функцию раскладки
Then она завершается и возвращает координаты всем узлам

### AC-FRONTEND-005

Given узел database с parent_id сервиса
When граф нарисован
Then узел БД визуально внутри сервиса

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
Then видны тип, sync или async, направление, метод, эндпоинт, русское описание и уверенность

### AC-FRONTEND-010

Given клик по узлу сервиса
When панель открыта
Then есть табы Обзор, Документация, API, Интеграции, Данные, Ссылки, История

### AC-FRONTEND-011

Given markdown с заголовком, таблицей, цитатой [!NOTE] и кодом
When открыт таб Документация
Then заголовок даёт якорь, таблица, callout и код отображаются

### AC-FRONTEND-012

Given в разделе блок mermaid с синтаксической ошибкой
When таб открыт
Then виден текст ошибки и исходник диаграммы, остальные табы открываются

### AC-FRONTEND-013

Given выбран shop, узел billing из payments
When граф открыт
Then у узла billing класс foreign-tenant и имя тенанта

### AC-FRONTEND-014

Given узел stale=true
When граф открыт
Then узел приглушён и виден текст «документация может быть неактуальна»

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

Given открыт граф и приходит SSE job.succeeded
When событие получено
Then граф запрашивается снова без полной перезагрузки страницы

### AC-FRONTEND-021

Given экран графа вне админки
When пользователь смотрит документацию
Then на экране нет поля редактирования markdown

### AC-FRONTEND-022

Given узел stub с ambiguous=true и кандидатами billing/payments и reporter/audit
When граф нарисован
Then рамка пунктирная, виден текст «неоднозначно», видны оба имени сервиса и оба имени тенанта, ни один кандидат не подставлен целью ребра
