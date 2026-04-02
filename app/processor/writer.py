from datetime import datetime

from app.common.constants import BRONZE_DIR, SILVER_CURATED_DIR, SILVER_ERROR_DIR
from app.local_simulator.local_storage import append_jsonl, write_parquet
from app.common.logger import get_logger

# what pipeline layer to write
logger = get_logger("Writer")


def write_bronze(record: dict) -> None:
    file_path = f"{BRONZE_DIR}/bronze_raw.jsonl"
    append_jsonl(file_path, record)


def write_silver_curated(records: list[dict]) -> None:
    logger.info("Writing the silver layer curated data into parquet file")
    if not records:
        return
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = f"{SILVER_CURATED_DIR}/silver_curated_{timestamp}.parquet"
    logger.info(file_path)
    write_parquet(file_path, records)


def write_silver_error(records: list[dict]) -> None:
    if not records:
        return
    logger.warning("Writing the silver layer error data into parquet file")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = f"{SILVER_ERROR_DIR}/silver_error_{timestamp}.parquet"
    write_parquet(file_path, records)
