from app.processor.scd_lookup import load_recipe_scd,get_standard_recipe

def test_scd_lookup_returns_correct_version():
    recipe = load_recipe_scd()
    result = get_standard_recipe(
        food_name="Chicken Biryani",
        ingredient_name="Rice",
        event_timestamp="2025-06-30 23:59:59",recipe_df=recipe
    )

    assert result is not None
    assert result["standard_qty_g"] == 220.0