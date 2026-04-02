from app.processor.transformer import transform_event
from app.processor.scd_lookup import load_recipe_scd,get_standard_recipe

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
        "event_timestamp": "2025-06-30 23:59:59",
    }
    recipe_df = load_recipe_scd()
    scd_record = get_standard_recipe(
        food_name=event["food_name"],
        ingredient_name=event["ingredient_name"],
        event_timestamp=event["event_timestamp"],
        recipe_df=recipe_df
    )

    transformed = transform_event(event,scd_record)

    assert "standard_qty_g" in transformed
    assert "waste_qty_g" in transformed
    assert "waste_pct" in transformed
    assert "recipe_version" in transformed
    assert "processing_status" in transformed
    assert transformed["processing_status"] == "SUCCESS"