from datetime import datetime, timezone

from app.common.constants import PIPELINE_VERSION
from app.common.logger import get_logger

#Helper functions specific to processor logic (Business/processing helpers)
logger = get_logger("utils")


def add_ingestion_metadata(record: dict) -> dict:
    logger.info("Adding utils...")
    record["ingested_at"] = datetime.now(timezone.utc).isoformat()
    record["pipeline_version"] = PIPELINE_VERSION
    return record
