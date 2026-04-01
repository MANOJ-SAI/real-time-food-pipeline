from app.processor.transformer import transform_event

def test_transform_event_adds_compliance_fields():
    event = {
        "event_id": "1",
        "batch_id": "B1",
        "food_name": "Chicken Biryani",
        "ingredient_name": "Rice",
        "actual_qty_g": 210,
        "calories": 273,
        "protein": 5.67,
        "plant_id": "PLANT_1",
        "shift": "A",
        "event_timestamp": "2026-03-31T10:00:00+00:00"
    }

    transformed, ok = transform_event(event)

    assert ok is True
    assert transformed["recipe_sk"] == 2
    assert transformed["compliance_status"] == "COMPLIANT"