import json
from pathlib import Path

from app.common.logger import get_logger

BASE_DIR = Path(__file__).resolve().parent  # e.g., /app/app/processor
SCHEMA_PATH = BASE_DIR.parent / "config" / "schema" / "food_event_schema.json"
logger = get_logger("Schemas")


def load_required_fields() -> list[str]:
    logger.info("Loading the required fields")
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)
    return schema
