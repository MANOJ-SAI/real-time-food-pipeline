from app.common.logger import get_logger
from app.processor.transformer import transform_event
from app.processor.utils import add_ingestion_metadata
from app.processor.validator import validate_event
from app.processor.writer import write_bronze

logger = get_logger("producer")


# The pipeline uses a hybrid ELT and ETL pattern:
# raw events are in Bronze for auditability (ELT),
# then it goes to validation and enrichment before loading to Silver curated/error layers (ETL).
def process_event(event: dict) -> tuple[dict, bool]:
    logger.info("Loading the raw data..")
    write_bronze(event.copy())  # Raw data is loaded first.

    logger.info("Validating the generated event")
    is_valid, errors = validate_event(event)  # Then it is validated
    if not is_valid:
        event["event_reason"] = ";".join(errors)
        event = add_ingestion_metadata(event)
        logger.warning("Validation is failed")
        return event, False

    logger.info("Validation is successfully done")
    logger.info("transforming the validated event")
    transformed_event, is_transform_success = transform_event(event)  # transformed
    transformed_event = add_ingestion_metadata(transformed_event)

    if not is_transform_success:
        logger.info("Transformation Failed")
        return transformed_event, False

    logger.info("Transformation is done successfully")
    return transformed_event, True
