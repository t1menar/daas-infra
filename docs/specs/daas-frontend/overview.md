# daas-frontend

React 19 и TypeScript, сборка Vite. Граф: `@xyflow/react` 12 и `elkjs` 0.9. Стандарты: [../../engineering-standards.md](../../engineering-standards.md).

Пользовательский ввод вне админки - только формы создания тенанта и сервиса. Документацию руками не правят.

## Дерево

```text
daas-frontend/
  src/main.tsx
  src/api/client.ts
  src/api/types.ts
  src/graph/layout.ts
  src/graph/edges.ts
  src/lib/markdown.tsx
  src/lib/mermaid.ts
  src/lib/tenant.ts
  src/screens/GraphScreen.tsx
  src/screens/CreateTenant.tsx
  src/screens/CreateService.tsx
  src/screens/SearchScreen.tsx
  src/screens/admin/JobsScreen.tsx
  src/screens/admin/JobScreen.tsx
  src/screens/admin/DlqScreen.tsx
  src/screens/admin/StubsScreen.tsx
  src/screens/admin/ServiceEdit.tsx
  src/screens/admin/TenantEdit.tsx
  src/components/NodePanel.tsx
  eslint.config.js
  prettier.config.js
  vite.config.ts
  Dockerfile
  README.md
```

Клиент API ходит на `VITE_API_BASE_URL` (`/api/v1`). Типы ответов повторяют схемы OpenAPI, генератор не подключается: типы пишутся руками по YAML и сверяются тестом, который читает пример из спеки.

Покрытие 70% lines в `src/api`, `src/graph`, `src/lib`. Компоненты экранов проверяются Playwright по AC-FRONTEND.

Линтер: `typescript-eslint` recommended, prettier, `strict: true`, `any` запрещён.
