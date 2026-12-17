# Статусы задач

Cloud agent пишет сюда файл `<TASK-ID>.md` и не правит backlog.

```markdown
# T-CORE-001
- status: open
- spec: spec-v1.0
- pr: https://github.com/...
- sha:
- ac: AC-CORE-001
- сделано: каркас запущен
- тесты: go test ./... зелёный
```

`status`: `open`, `in_progress`, `done`.

После мёрджа бот-участник переносит эти поля в [../backlog.md](../backlog.md) и [../PROJECT_STATE.md](../PROJECT_STATE.md).
