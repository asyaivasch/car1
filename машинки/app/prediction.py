def calculate_recommendation(current_mileage: int, last_service_mileage: int | None,
                             interval_km: int = 10000) -> dict:
    """Простая демонстрационная рекомендация по пробегу."""
    last_mileage = last_service_mileage if last_service_mileage is not None else 0
    due_at = last_mileage + interval_km
    remaining = max(due_at - current_mileage, 0)
    return {
        "last_service_mileage": last_mileage,
        "recommended_service_mileage": due_at,
        "km_remaining": remaining,
        "recommendation": "ТО требуется сейчас" if remaining == 0 else f"Запланировать ТО через {remaining} км",
    }
