import os
from datetime import date, datetime
from typing import Optional

import psycopg
import requests
from prediction import calculate_recommendation
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Прогнозирование и планирование ТО автомобилей",
              description="Учебный проект ВКР: Flyway + PostgreSQL + HashiCorp Vault",
              version="1.0.0")

def read_db_secret():
    vault_addr = os.getenv("VAULT_ADDR", "http://vault:8200")
    vault_token = os.getenv("VAULT_TOKEN", "dev-root-token")
    try:
        response = requests.get(
            f"{vault_addr}/v1/secret/data/maintenance/database",
            headers={"X-Vault-Token": vault_token},
            timeout=5,
        )
        response.raise_for_status()
        return response.json()["data"]["data"]
    except Exception as exc:
        raise RuntimeError(f"Не удалось получить секрет БД из Vault: {exc}") from exc

def db_connect():
    secret = read_db_secret()
    return psycopg.connect(
        host=secret["host"],
        port=int(secret.get("port", 5432)),
        dbname=secret["dbname"],
        user=secret["username"],
        password=secret["password"],
    )

class CarCreate(BaseModel):
    make: str = Field(min_length=1, max_length=80)
    model: str = Field(min_length=1, max_length=80)
    year: Optional[int] = Field(default=None, ge=1950, le=2100)
    vin: Optional[str] = Field(default=None, max_length=17)
    mileage: int = Field(ge=0)

class MaintenanceCreate(BaseModel):
    car_id: int
    maintenance_date: date
    mileage: int = Field(ge=0)
    work_type: str = Field(min_length=1, max_length=120)
    description: Optional[str] = None

@app.get("/health")
def health():
    try:
        with db_connect() as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "database": "connected", "secrets": "loaded from Vault"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))

@app.get("/cars")
def list_cars():
    with db_connect() as conn:
        rows = conn.execute(
            "SELECT id, make, model, year, vin, mileage, created_at FROM cars ORDER BY id"
        ).fetchall()
    return [dict(zip(["id","make","model","year","vin","mileage","created_at"], row)) for row in rows]

@app.post("/cars", status_code=201)
def create_car(car: CarCreate):
    try:
        with db_connect() as conn:
            row = conn.execute(
                """INSERT INTO cars(make, model, year, vin, mileage)
                   VALUES (%s, %s, %s, %s, %s)
                   RETURNING id, make, model, year, vin, mileage""",
                (car.make, car.model, car.year, car.vin, car.mileage),
            ).fetchone()
        return dict(zip(["id","make","model","year","vin","mileage"], row))
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Автомобиль с таким VIN уже существует")

@app.post("/maintenance", status_code=201)
def add_maintenance(item: MaintenanceCreate):
    with db_connect() as conn:
        exists = conn.execute("SELECT id FROM cars WHERE id=%s", (item.car_id,)).fetchone()
        if not exists:
            raise HTTPException(status_code=404, detail="Автомобиль не найден")
        row = conn.execute(
            """INSERT INTO maintenance_records(car_id, maintenance_date, mileage, work_type, description)
               VALUES (%s, %s, %s, %s, %s)
               RETURNING id, car_id, maintenance_date, mileage, work_type, description""",
            (item.car_id, item.maintenance_date, item.mileage, item.work_type, item.description),
        ).fetchone()
    return dict(zip(["id","car_id","maintenance_date","mileage","work_type","description"], row))

@app.get("/cars/{car_id}/maintenance")
def maintenance_history(car_id: int):
    with db_connect() as conn:
        rows = conn.execute(
            """SELECT id, maintenance_date, mileage, work_type, description
               FROM maintenance_records WHERE car_id=%s ORDER BY maintenance_date DESC""",
            (car_id,),
        ).fetchall()
    return [dict(zip(["id","maintenance_date","mileage","work_type","description"], row)) for row in rows]

@app.get("/cars/{car_id}/prediction")
@app.get("/cars/{car_id}/prediction")
def predict_maintenance(car_id: int):
    # Учебная эвристика: плановое ТО каждые 10 000 км.
    with db_connect() as conn:
        car = conn.execute("SELECT id, make, model, mileage FROM cars WHERE id=%s", (car_id,)).fetchone()
        if not car:
            raise HTTPException(status_code=404, detail="Автомобиль не найден")
        last = conn.execute(
            "SELECT mileage, maintenance_date FROM maintenance_records WHERE car_id=%s ORDER BY mileage DESC LIMIT 1",
            (car_id,),
        ).fetchone()
    result = calculate_recommendation(car[3], last[0] if last else None)
    return {
        "car_id": car[0], "vehicle": f"{car[1]} {car[2]}",
        "current_mileage": car[3], **result,
        "note": "Демонстрационная эвристика; не является диагностикой и заменяет модель ВКР только на этапе прототипа."
    }
