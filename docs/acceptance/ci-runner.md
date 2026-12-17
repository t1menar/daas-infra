# Приёмка daas-ci-runner

### AC-CIRUNNER-001

Given core отдаёт сервис с target_branch main и sha 0123456789abcdef0123456789abcdef01234567
When запущена команда update на ветке main
Then первый запрос - GET /api/v1/services/{id}, второй после проверки ветки - GET last-documented-sha, в его ответе этот sha

### AC-CIRUNNER-002

Given есть diff одного изменённого файла
When команда постит обновление
Then в теле есть files.status=modified и непустой diff_gzip_base64, ответ core 202

### AC-CIRUNNER-003

Given текущая ветка develop, целевая main
When команда запущена
Then POST не выполняется и код выхода 0

### AC-CIRUNNER-004

Given файл examples/gitlab-ci.yml
When его читают
Then в job docs есть allow_failure true и правило только на DAAS_TARGET_BRANCH

### AC-CIRUNNER-005

Given core не слушает порт
When команда update
Then код выхода 4

### AC-CIRUNNER-006

Given в окружении лежит посторонний токен
When команда пишет лог
Then в stdout нет подстроки токена и нет заголовка Authorization

### AC-CIRUNNER-007

Given DAAS_TARGET_BRANCH=develop, а GET сервиса возвращает target_branch main
When команда update
Then код выхода 2 и в логе BRANCH_MISMATCH, POST не выполняется

### AC-CIRUNNER-008

Given last-documented-sha отвечает 409 SERVICE_NOT_READY
When команда update
Then код выхода 3

### AC-CIRUNNER-009

Given documented sha ещё null
When команда собирает тело
Then поля diff_gzip_base64 в JSON нет

### AC-CIRUNNER-010

Given git diff --name-status содержит A, M, D и R
When тело собрано
Then status файлов равны added, modified, deleted, renamed

### AC-CIRUNNER-011

Given файл examples/github-actions.yml
When его читают
Then в нём есть daas-ci-runner update и push в ветку из vars.DAAS_TARGET_BRANCH

### AC-CIRUNNER-012

Given репозиторий daas-ci-runner
When смотрят workflow CI в .github/workflows
Then есть job lint, job unit с порогом 80% statements пакетов internal и job сборки образа linux/amd64 и linux/arm64
