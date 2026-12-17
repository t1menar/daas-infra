# Приёмка daas-ci-runner

### AC-CIRUNNER-001

Given core отдаёт sha 0123456789abcdef0123456789abcdef01234567
When запущена команда update на целевой ветке
Then первый запрос runner - GET last-documented-sha, и в его ответе этот sha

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
