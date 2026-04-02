from app.common.file_utils import append_jsonl
from app.common.logger import get_logger
from app.processor.scd_lookup import get_standard_recipe
from app.processor.transformer import transform_event
from app.processor.validator import validate_event
from config.settings import (
    BRONZE_FILE,
    SILVER_CURATED_JSONL_FILE,
    SILVER_ERROR_JSONL_FILE,
)

logger = get_logger("Processor")


def process_event(event: dict, recipe_df) -> dict:
    batch_id = event.get("batch_id")
    logger.info(f"Processing started batch_id={batch_id}")

    # Bronze = raw immutable append
    append_jsonl(BRONZE_FILE, event)

    # Validation
    is_valid, errors = validate_event(event)

    if not is_valid:
        error_record = {
            "raw_event": event,
            "validation_errors": errors,
            "processing_status": "VALIDATION_FAILED"
        }

        append_jsonl(SILVER_ERROR_JSONL_FILE, error_record)

        logger.warning(f"Processing failed validation batch_id={batch_id}")
        return {"status": "error", "record": error_record}

    # SCD Type 2 lookup
    scd_record = get_standard_recipe(
        food_name=event["food_name"],
        ingredient_name=event["ingredient_name"],
        event_timestamp=event["event_timestamp"],
        recipe_df=recipe_df
    )

    # Transform
    transformed_record = transform_event(event, scd_record)

    # Silver curated
    append_jsonl(SILVER_CURATED_JSONL_FILE, transformed_record)

    logger.info(f"Processing completed batch_id={batch_id}")
    return {"status": "success", "record": transformed_record}
