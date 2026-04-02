import json

import pandas as pd

from app.common.file_utils import append_jsonl, ensure_parent_dir
from app.common.logger import get_logger
from app.processor.scd_lookup import get_standard_recipe
from app.processor.transformer import transform_event
from app.processor.validator import validate_event
from app.producer.event_generator import _utc_now_iso
from app.settings import (
    BRONZE_FILE,
    SILVER_CURATED_JSONL_FILE,
    SILVER_ERROR_JSONL_FILE, RUN_SUMMARY_PATH, ERROR_SUMMARY_PATH, DATA_QUALITY_REPORT_PATH,
)

logger = get_logger("Processor")


def process_event(event: dict, recipe_df) -> dict:
    batch_id = event.get("batch_id")
    logger.info(f"Processing started batch_id={batch_id}")

    # Bronze = rawly immutably append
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


def write_run_summary(
        bronze_file_name: str,
        bronze_input_count: int,
        valid_count: int,
        bad_count: int,
        curated_count: int,
        plant_summary_count: int,
        food_summary_count: int,
        status: str = "SUCCESS"
):
    run_timestamp = _utc_now_iso()
    summary = {
        "run_timestamp_utc": run_timestamp,
        "bronze_file_name": bronze_file_name,
        "bronze_input_count": bronze_input_count,
        "valid_count": valid_count,
        "bad_count": bad_count,
        "curated_count": curated_count,
        "plant_summary_count": plant_summary_count,
        "food_summary_count": food_summary_count,
        "status": status,
    }
    # ensure_parent_dir(RUN_SUMMARY_PATH)
    with open(RUN_SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=4)

    logger.info(f"Run summary written to {RUN_SUMMARY_PATH}")
    return run_timestamp


def build_data_quality_report(
        run_timestamp: str,
        bronze_input_count: int,
        valid_count: int,
        bad_count: int,
        curated_count: int,
        status: str,
):
    total_count = bronze_input_count if bronze_input_count > 0 else 1

    valid_pct = round((valid_count / total_count) * 100, 2)
    bad_pct = round((bad_count / total_count) * 100, 2)

    report_df = pd.DataFrame([{
        "run_timestamp_utc": run_timestamp,
        "bronze_input_count": bronze_input_count,
        "valid_count": valid_count,
        "bad_count": bad_count,
        "valid_pct": valid_pct,
        "bad_pct": bad_pct,
        "curated_count": curated_count,
        "status": status,
    }])
    ensure_parent_dir(DATA_QUALITY_REPORT_PATH)
    report_df.to_csv(DATA_QUALITY_REPORT_PATH, index=False)
    logger.info(f"Data quality report written to {DATA_QUALITY_REPORT_PATH}")


def build_error_summary():
    if not SILVER_ERROR_JSONL_FILE.exists():
        logger.warning("Silver error file not found; error summary not built")
        return 0

    records = []

    with open(SILVER_ERROR_JSONL_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            try:
                record = json.loads(line)
                validation_errors = record.get("validation_errors", [])

                for err in validation_errors:
                    records.append({"validation_errors": err})

            except json.JSONDecodeError:
                logger.warning("Skipping malformed JSON line in silver error file")

    if not records:
        logger.warning("No validation errors found; error summary not built")
        empty_df = pd.DataFrame(columns=["validation_error", "error_count"])
        empty_df.to_csv(ERROR_SUMMARY_PATH, index=False)
        return 0

    error_df = pd.DataFrame(records)

    summary_df = (
        error_df.groupby("validation_errors", as_index=False)
        .size()
        .rename(columns={"size": "error_count"})
        .sort_values(by="error_count", ascending=False)
    )
    ensure_parent_dir(ERROR_SUMMARY_PATH)
    summary_df.to_csv(ERROR_SUMMARY_PATH, index=False)
    logger.info(f"Error summary written to {ERROR_SUMMARY_PATH}")

    return len(summary_df)
