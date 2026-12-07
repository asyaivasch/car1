# Архитектура приложения

## Компоненты

- FastAPI предоставляет HTTP API.
- Приложение получает пароль и параметры подключения из Vault KV v2 при обращении к БД.
- PostgreSQL хранит автомобили и записи об обслуживании.
- Flyway версионирует структуру БД и применяет SQL-миграции при развёртывании.

## Mermaid-схема компонентов

```mermaid
flowchart LR
    U[Пользователь] -->|HTTP / Swagger| API[FastAPI]
    API -->|Чтение секрета| V[HashiCorp Vault KV v2]
    API -->|SQL| DB[(PostgreSQL)]
    F[Flyway] -->|Применение SQL миграций| DB
    S[Docker Compose] --> API
    S --> V
    S --> DB
    S --> F
```

## Mermaid-схема данных

```mermaid
erDiagram
    CARS ||--o{ MAINTENANCE_RECORDS : has
    CARS {
        bigint id PK
        varchar make
        varchar model
        smallint year
        varchar vin UK
        int mileage
        timestamp created_at
    }
    MAINTENANCE_RECORDS {
        bigint id PK
        bigint car_id FK
        date maintenance_date
        int mileage
        varchar work_type
        text description
    }
```

## Mermaid-схема получения прогноза

```mermaid
sequenceDiagram
    actor User as Пользователь
    participant API as FastAPI
    participant Vault as Vault
    participant DB as PostgreSQL
    User->>API: GET /cars/{id}/prediction
    API->>Vault: Получить секрет database
    Vault-->>API: host, dbname, username, password
    API->>DB: Запрос автомобиля и последнего ТО
    DB-->>API: Пробег и история
    API->>API: Рассчитать рекомендацию
    API-->>User: Прогноз и рекомендуемый пробег
```
