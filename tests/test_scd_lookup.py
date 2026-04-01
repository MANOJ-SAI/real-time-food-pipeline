from app.processor.scd_lookup import get_applicable_standard

def test_scd_lookup_returns_correct_version():
    result = get_applicable_standard(
        food_name="Chicken Biryani",
        ingredient_name="Rice",
        event_timestamp="2026-03-31T10:00:00+00:00"
    )

    assert result is not None
    assert result["std_qty_g"] == 210.0