import time

from app.cloud.gcs_uploader import upload_pipeline_outputs_to_gcs
from app.common.file_utils import reset_output_files
from app.common.logger import get_logger
from app.gold.kpi_builder import build_gold_outputs
from app.processor.processor import process_event, write_run_summary, build_data_quality_report, build_error_summary
from app.processor.scd_lookup import load_recipe_scd
from app.producer.event_generator import generate_bad_event, generate_food_event, _utc_now_iso
from app.settings import (
    BRONZE_FILE,
    SILVER_CURATED_JSONL_FILE,
    SILVER_ERROR_JSONL_FILE,
)

# local_simulator/main.py is my local bulk event generator used to simulate continuous good
# and bad food-production events for testing bronze, silver, gold, and validation flows.
logger = get_logger("local simulator main")


def main():
    error_count = 0
    success_count = 0
    bronze_input_count = 0
    logger.info("Local streaming simulation started")

    reset_output_files([
        BRONZE_FILE,
        SILVER_CURATED_JSONL_FILE,
        SILVER_ERROR_JSONL_FILE,
    ])

    recipe_df = load_recipe_scd()

    total_events = 12
    # It produces the events
    for i in range(total_events):
        logger.info(f"Streaming event number={i + 1}")
        bronze_input_count+=1

        # Inject a few intentionally bad records
        if i in [3, 8]:
            event = generate_bad_event()
        else:
            event = generate_food_event()

        result = process_event(event, recipe_df)

        if result["status"] == "success":
            success_count += 1
        else:
            error_count += 1

        logger.info(
            f"Event result number={i + 1} status={result['status']}"
        )

        time.sleep(1)

    # End-of-run local analytical materialization
    plant_summary_count, food_summary_count, curated_count = build_gold_outputs()
    job_status = "SUCCESS" if error_count == 0 else "PARTIAL_SUCCESS"

    # write run_summary
    run_timestamp = write_run_summary(
        bronze_file_name=BRONZE_FILE.name,
        bronze_input_count=bronze_input_count,
        valid_count=success_count,
        bad_count=error_count,
        curated_count=curated_count,
        plant_summary_count=plant_summary_count,
        food_summary_count=food_summary_count,
        status=job_status
    )
    # build dat quality report
    build_data_quality_report(run_timestamp,bronze_input_count, success_count, error_count, curated_count, job_status)

    # build the error summary report
    build_error_summary()

    uploaded_count = upload_pipeline_outputs_to_gcs()

    logger.info(f"Pipeline outputs uploaded to GCS count={uploaded_count}")
    logger.info("Local streaming simulation completed")


if __name__ == "__main__":
    main()
