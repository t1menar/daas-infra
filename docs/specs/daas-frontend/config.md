# Конфиг daas-frontend

Единственная переменная сборки: `VITE_API_BASE_URL`, дефолт `/api/v1`.

Образ nginx внутри контейнера фронтенда отдаёт статику. Снаружи порт не публикуется: это делает крайний Nginx. `Dockerfile` собирает Vite и копирует `dist` в `nginx:1.27-alpine`.

README сервиса описывает `npm ci`, `npm run dev`, `npm test`, `npm run lint`.
