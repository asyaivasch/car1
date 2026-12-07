from app.prediction import calculate_recommendation

def test_recommends_next_service_when_mileage_below_interval():
    result = calculate_recommendation(8500, 0)
    assert result["recommended_service_mileage"] == 10000
    assert result["km_remaining"] == 1500
    assert result["recommendation"] == "Запланировать ТО через 1500 км"

def test_service_due_when_interval_reached():
    result = calculate_recommendation(10000, 0)
    assert result["km_remaining"] == 0
    assert result["recommendation"] == "ТО требуется сейчас"

def test_uses_last_service_mileage():
    result = calculate_recommendation(24500, 20000)
    assert result["recommended_service_mileage"] == 30000
    assert result["km_remaining"] == 5500

def test_no_history_starts_from_zero():
    result = calculate_recommendation(1200, None)
    assert result["last_service_mileage"] == 0
    assert result["km_remaining"] == 8800

def test_custom_interval():
    result = calculate_recommendation(8000, 5000, interval_km=5000)
    assert result["recommended_service_mileage"] == 10000
    assert result["km_remaining"] == 2000
