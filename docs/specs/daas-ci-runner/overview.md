# daas-ci-runner

Go 1.23, один бинарь `daas-ci-runner`. Слои: CLI handler в `cmd`, use case в `internal/update`, HTTP-клиент в `internal/coreclient`.

```text
daas-ci-runner/
  cmd/daas-ci-runner/main.go
  internal/config/config.go
  internal/update/run.go
  internal/coreclient/client.go
  internal/diff/diff.go
  .golangci.yml
  Dockerfile
  README.md
  examples/gitlab-ci.yml
  examples/github-actions.yml
  testdata/update.json
```

Покрытие 80% statements `internal`.

## Команда

```text
daas-ci-runner update
```

Env: `DAAS_CORE_URL`, `DAAS_SERVICE_ID`, `DAAS_TARGET_BRANCH` (может быть пустым), `DAAS_LOG_LEVEL`.

Шаги:

1. `GET /api/v1/services/{id}` и прочитать `target_branch`. Если env `DAAS_TARGET_BRANCH` не пуст и не равен ветке сервиса, выход 2, в лог код `BRANCH_MISMATCH`.
2. Текущая ветка: `CI_COMMIT_BRANCH`, если не пуст, иначе `GITHUB_REF_NAME`, иначе `git rev-parse --abbrev-ref HEAD`. Значение `HEAD` считается пустым именем. Если имя не равно целевой ветке, выход 0 и лог «пропуск, не целевая ветка».
3. `GET .../last-documented-sha`. 409 `SERVICE_NOT_READY` - выход 3.
4. `head` = `git rev-parse HEAD`. `base` = sha из ответа или пусто.
5. Если base задан и его нет в локальной истории, до пяти раз `git fetch --deepen=200`, затем один `git fetch --unshallow`. После этого base всё ещё отсутствует - выход 4, код `GIT_CLONE`. Затем `git diff --name-status` между base и head. Статусы A/M/D/R мапятся на `added`, `modified`, `deleted`, `renamed`.
6. Diff `git diff base..head` сжимается gzip и кодируется base64. Если base пуст, diff не шлётся, поле отсутствует: core выставит полный реанализ.
7. `POST .../updates`. Ожидается 202. Тело ответа логируется без diff. Иной код - выход 4.

Токены и заголовок Authorization не логируются. Runner сам токен не отправляет.

## Примеры CI

`examples/gitlab-ci.yml`:

```yaml
docs:
  stage: docs
  image: daas-ci-runner:local
  allow_failure: true
  rules:
    - if: $CI_COMMIT_BRANCH == $DAAS_TARGET_BRANCH
  script:
    - daas-ci-runner update
```

Стадия `docs` стоит после `test` в полном файле заказчика. В примере есть комментарий, что `needs: [test]` заказчик добавляет сам, если стадия test есть. Пример не содержит `needs`, чтобы он был валиден в репозитории без стадии test.

`examples/github-actions.yml` запускает ту же команду на `push` в ветку из `vars.DAAS_TARGET_BRANCH`.

`allow_failure: true` в GitLab означает, что ненулевой код runner не роняет пайплайн. Сам бинарь при недоступном core всё равно выходит с кодом 4.

AC: AC-CIRUNNER-001, AC-CIRUNNER-002, AC-CIRUNNER-003, AC-CIRUNNER-004, AC-CIRUNNER-005, AC-CIRUNNER-006, AC-CIRUNNER-012.
