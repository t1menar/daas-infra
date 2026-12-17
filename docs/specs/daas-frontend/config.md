# Конфиг daas-frontend

Единственная переменная сборки: `VITE_API_BASE_URL`, дефолт `/api/v1`.

Образ nginx внутри контейнера фронтенда отдаёт статику. Снаружи порт не публикуется: крайний Nginx проксирует на `frontend:8080`. `Dockerfile` собирает Vite и копирует `dist` в `nginx:1.27-alpine`. Процесс слушает 8080 от `USER daas` с uid 10001.

README сервиса описывает `npm ci`, `npm run dev`, `npm test`, `npm run lint`.
