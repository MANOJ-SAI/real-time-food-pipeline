from app.processor.validator import validate_event


def test_validate_event_success():
    event = {
        "event_id": "1",
        "batch_id": "B1",
        "food_name": "Chicken Biryani",
        "ingredient_name": "Rice",
        "actual_qty_g": 200,
        "calories": 260,
        "protein_g": 5.4,
        "plant_id": "PLANT_1",
        "shift": "SHIFT_A",
        "event_timestamp": "2026-03-31T10:00:00+00:00"
    }

    is_valid, errors = validate_event(event)

    assert is_valid is True
    assert errors == []
