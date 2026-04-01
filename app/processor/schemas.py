import json
from pathlib import Path

from app.common.logger import get_logger

SCHEMA_PATH = Path("configs/schema/food_event_schema.json")
logger = get_logger("Schemas")


def load_required_fields() -> list[str]:
    logger.info("Loading the required fields")
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)
    return schema
