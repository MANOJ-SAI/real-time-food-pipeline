import json
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path
from app.common.logger import get_logger

CONFIG_PATH = Path("configs/foods.json")
logger=get_logger("event generator")

# reads JSON config
def load_food_config() -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


# creates 1 batch and 1 event per ingredient
def generate_food_events() -> list[dict]:
    logger.info("Generating new food production event")
    config = load_food_config()

    selected_food = random.choice(config["foods"])

    batch_id = f"BATCH-{uuid.uuid4().hex[:8].upper()}"
    plant_id = random.choice(["PLANT_1", "PLANT_2"])
    shift = random.choice(["A", "B", "C"])

    events = []

    for ingredient in selected_food["ingredients"]:
        variance = random.uniform(-0.08, 0.08)
        actual_qty = round(ingredient["std_qty_g"] * (1 + variance), 2)

        calories = round((actual_qty / 100) * ingredient['calories_per_100g'], 2)
        protein = round((actual_qty / 100) * ingredient['protein_per_100g'], 2)

        event = {
            "event_id": str(uuid.uuid4()),
            "batch_id": batch_id,
            "food_name": selected_food["food_name"],
            "ingredient_name": ingredient["ingredient_name"],
            "actual_qty_g": actual_qty,
            "calories": calories,
            "protein": protein,
            "plant_id": plant_id,
            "shift": shift,
            "event_timestamp": datetime.now(timezone.utc).isoformat()
        }
        logger.info(f"Generated event batch_id={event['batch_id']} food={event['food_name']}")
        events.append(event)

    return events