import time

from app.common.file_utils import reset_output_files
from app.common.logger import get_logger
from app.gold.kpi_builder import build_gold_outputs
from app.processor.processor import process_event
from app.processor.scd_lookup import load_recipe_scd
from app.producer.event_generator import generate_bad_event, generate_food_event
from config.settings import (
    BRONZE_FILE,
    SILVER_CURATED_JSONL_FILE,
    SILVER_ERROR_JSONL_FILE,
)
# local_simulator/main.py is my local bulk event generator used to simulate continuous good
# and bad food-production events for testing bronze, silver, gold, and validation flows.
logger = get_logger("local simulator main")


def main():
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

        # Inject a few intentionally bad records
        if i in [3, 8]:
            event = generate_bad_event()
        else:
            event = generate_food_event()

        result = process_event(event, recipe_df)

        logger.info(
            f"Event result number={i + 1} status={result['status']}"
        )

        time.sleep(1)

    # End-of-run local analytical materialization
    build_gold_outputs()

    logger.info("Local streaming simulation completed")


if __name__ == "__main__":
    main()
