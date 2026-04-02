import random
import uuid
from datetime import datetime, timezone

# event_generator is used for generate simulated food production events for the streaming pipeline.
FOOD_RECIPES = {
    "Chicken Biryani": [
        {"ingredient_name": "Rice", "standard_qty_g": 250, "calories": 325, "protein_g": 6.5, "fat_g": 0.8,
         "carbs_g": 72},
        {"ingredient_name": "Chicken", "standard_qty_g": 180, "calories": 297, "protein_g": 27, "fat_g": 20,
         "carbs_g": 0},
        {"ingredient_name": "Oil", "standard_qty_g": 20, "calories": 177, "protein_g": 0, "fat_g": 20, "carbs_g": 0},
        {"ingredient_name": "Spices", "standard_qty_g": 15, "calories": 40, "protein_g": 1.2, "fat_g": 1.0,
         "carbs_g": 7},
    ],
    "Mango Juice": [
        {"ingredient_name": "Mango Pulp", "standard_qty_g": 200, "calories": 120, "protein_g": 1.0, "fat_g": 0.6,
         "carbs_g": 30},
        {"ingredient_name": "Sugar", "standard_qty_g": 25, "calories": 97, "protein_g": 0, "fat_g": 0, "carbs_g": 25},
        {"ingredient_name": "Water", "standard_qty_g": 150, "calories": 0, "protein_g": 0, "fat_g": 0, "carbs_g": 0},
    ],
    "Dry Fruit Mix": [
        {"ingredient_name": "Almonds", "standard_qty_g": 50, "calories": 290, "protein_g": 10.5, "fat_g": 25,
         "carbs_g": 10},
        {"ingredient_name": "Cashews", "standard_qty_g": 40, "calories": 221, "protein_g": 7.3, "fat_g": 17.8,
         "carbs_g": 12.4},
        {"ingredient_name": "Raisins", "standard_qty_g": 30, "calories": 90, "protein_g": 0.9, "fat_g": 0.1,
         "carbs_g": 24},
    ],
}

PLANTS = ["PLANT_1", "PLANT_2"]
SHIFTS = ["SHIFT_A", "SHIFT_B", "SHIFT_C"]


# Return current UTC timestamp in ISO format.
def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# Generate one valid food production event
def generate_food_event() -> dict:
    food_name = random.choice(list(FOOD_RECIPES.keys()))
    ingredient = random.choice(FOOD_RECIPES[food_name])

    standard_qty = ingredient["standard_qty_g"]

    # Simulate actual usage deviation around the standard
    deviation_percent = random.uniform(-0.15, 0.15)  # -15% to +15%
    actual_qty = round(standard_qty * (1 + deviation_percent), 2)

    event = {
        "event_id": str(uuid.uuid4()),
        "batch_id": f"BATCH-{random.randint(1000, 9999)}",
        "food_name": food_name,
        "ingredient_name": ingredient["ingredient_name"],
        "actual_qty_g": actual_qty,
        "plant_id": random.choice(PLANTS),
        "shift": random.choice(SHIFTS),
        "event_timestamp": _utc_now_iso(),
        "calories": ingredient["calories"],
        "protein_g": ingredient["protein_g"],
        "fat_g": ingredient["fat_g"],
        "carbs_g": ingredient["carbs_g"],
    }

    return event


# Generate one intentionally invalid/bad event for testing validation and error handling.
def generate_bad_event() -> dict:
    bad_patterns = [
        {
            "event_id": str(uuid.uuid4()),
            "batch_id": f"BATCH-{random.randint(1000, 9999)}",
            "food_name": "Chicken Biryani",
            "ingredient_name": None,  # invalid
            "actual_qty_g": 100,
            "plant_id": "PLANT_1",
            "shift": "SHIFT_A",
            "event_timestamp": _utc_now_iso(),
            "calories": 100,
            "protein_g": 10,
            "fat_g": 5,
            "carbs_g": 20,
        },
        {
            "event_id": str(uuid.uuid4()),
            "batch_id": f"BATCH-{random.randint(1000, 9999)}",
            "food_name": "Mango Juice",
            "ingredient_name": "Sugar",
            "actual_qty_g": -50,  # invalid
            "plant_id": "PLANT_2",
            "shift": "SHIFT_B",
            "event_timestamp": _utc_now_iso(),
            "calories": 97,
            "protein_g": 0,
            "fat_g": 0,
            "carbs_g": 25,
        },
        {
            "event_id": str(uuid.uuid4()),
            "batch_id": f"BATCH-{random.randint(1000, 9999)}",
            "food_name": None,  # invalid
            "ingredient_name": "Rice",
            "actual_qty_g": 200,
            "plant_id": "PLANT_1",
            "shift": "SHIFT_C",
            "event_timestamp": _utc_now_iso(),
            "calories": 325,
            "protein_g": 6.5,
            "fat_g": 0.8,
            "carbs_g": 72,
        },
        {
            "event_id": str(uuid.uuid4()),
            "batch_id": f"BATCH-{random.randint(1000, 9999)}",
            "food_name": "Dry Fruit Mix",
            "ingredient_name": "Almonds",
            "actual_qty_g": "INVALID_TEXT",  # invalid datatype
            "plant_id": "PLANT_2",
            "shift": "SHIFT_A",
            "event_timestamp": _utc_now_iso(),
            "calories": 290,
            "protein_g": 10.5,
            "fat_g": 25,
            "carbs_g": 10,
        },
    ]

    return random.choice(bad_patterns)
