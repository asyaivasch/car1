# Инструкция по развёртыванию

## Локальный запуск

1. Установить Docker и Docker Compose.
2. Перейти в каталог проекта.
3. Скопировать `.env.example` в `.env`.
4. Выполнить `docker compose up --build`.
5. Дождаться успешного запуска контейнеров `vault-seed`, `flyway` и `app`.
6. Перейти в http://localhost:8000/docs и проверить `/health`.

## Компоненты запуска

- PostgreSQL 16 — постоянная БД приложения.
- HashiCorp Vault — dev-сервер хранилища секретов.
- `vault-seed` — одноразовый контейнер, записывающий параметры подключения в KV v2.
- Flyway — выполняет SQL-миграции из `flyway/sql`.
- FastAPI — REST API приложения.

## Проверка миграции

При запуске Flyway применяет `V1__create_vehicle_and_maintenance_tables.sql`. Таблица `flyway_schema_history` содержит сведения о применённых версиях. Новое изменение схемы следует добавлять новым файлом, например `V2__add_service_cost.sql`, а не изменять уже применённую миграцию.

## Устранение неполадок

- Если приложение не стартует, проверить `docker compose logs app vault flyway vault-seed`.
- Если БД недоступна, проверить `docker compose ps` и `docker compose logs postgres`.
- При изменении пароля в `.env` нужно согласованно обновить пароль PostgreSQL и секрет в Vault; для чистого учебного запуска можно выполнить `docker compose down -v` и затем снова `docker compose up --build`.
