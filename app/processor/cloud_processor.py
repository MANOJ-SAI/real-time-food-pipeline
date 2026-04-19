import json
from datetime import datetime, timezone

from app.common.logger import get_logger
from app.processor.scd_lookup import get_standard_recipe
from app.processor.transformer import transform_event
from app.processor.validator import validate_event

logger = get_logger("cloud_processor")


# reuses validation, SCD lookup, transform logic, does not write local JSONL files
# returns structured records for BigQuery silver tables
def process_event_for_cloud(event: dict, recipe_df) -> dict:
    batch_id = event.get("batch_id")
    logger.info(f"Cloud processing started batch_id={batch_id}")

    # 1) Validation
    is_valid, errors = validate_event(event)

    if not is_valid:
        error_record = {
            "raw_payload": json.dumps(event),
            "error_reason": "; ".join(errors),
            "ingested_at": datetime.now(timezone.utc).isoformat(),
            "pipeline_version": "v1"
        }

        logger.warning(f"Cloud processing validation failed batch_id={batch_id}")
        return {
            "status": "error",
            "error_record": error_record
        }
    else:
        # 2) SCD lookup
        scd_record = get_standard_recipe(
            food_name=event["food_name"],
            ingredient_name=event["ingredient_name"],
            event_timestamp=event["event_timestamp"],
            recipe_df=recipe_df
        )

        # 3) Transform
        transformed_record = transform_event(event, scd_record)

        if scd_record is None:
            logger.warning(f"Cloud processing NO_SCD_MATCH batch_id={batch_id}")
            # error_record = {
            #     "raw_payload": json.dumps(event),
            #     "error_reason": "No matching recipe standard found in SCD reference",
            #     "ingested_at": datetime.now(timezone.utc).isoformat(),
            #     "pipeline_version": "v1"
            # }
            #
            # logger.warning(f"Cloud processing SCD lookup failed batch_id={batch_id}")
            # return {
            #     "status": "error",
            #     "error_record": error_record
            # }


    # 3) Transform
    transformed_record = transform_event(event, scd_record)

    # 4) Map to BigQuery Silver schema
    curated_record = {
        "event_id": transformed_record.get("event_id"),
        "batch_id": transformed_record.get("batch_id"),
        "food_name": transformed_record.get("food_name"),
        "ingredient_name": transformed_record.get("ingredient_name"),
        "actual_qty_g": transformed_record.get("actual_qty_g"),
        "calories": transformed_record.get("calories"),
        "protein": transformed_record.get("protein_g"),  # map from protein_g -> protein
        "plant_id": transformed_record.get("plant_id"),
        "shift": transformed_record.get("shift"),
        "event_timestamp": transformed_record.get("event_timestamp"),
        # "recipe_sk": transformed_record.get("recipe_sk"),  # removed
        "recipe_version": transformed_record.get("recipe_version"),  # new
        "std_qty_g": transformed_record.get("standard_qty_g"),
        "deviation_qty_g": transformed_record.get("deviation_qty_g"),
        "deviation_pct": transformed_record.get("deviation_pct"),
        "compliance_status": transformed_record.get("compliance_status"),
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "pipeline_version": "v1"
    }

    logger.info(f"Cloud processing completed batch_id={batch_id}")
    return {
        "status": "success",
        "curated_record": curated_record
    }
