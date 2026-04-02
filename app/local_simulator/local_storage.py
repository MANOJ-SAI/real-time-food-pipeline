import json
from pathlib import Path

import pandas as pd

from app.common.constants import (
    BRONZE_DIR,
    SILVER_CURATED_DIR,
    SILVER_ERROR_DIR,
    GOLD_DIR,
)
from app.common.logger import get_logger
from config.settings import MONITORING_DIR

# ONLY simulator-side local landing support
logger = get_logger("local_storage")


def ensure_directories() -> None:
    logger.info("Check and Create the required directories")
    Path(BRONZE_DIR).mkdir(parents=True, exist_ok=True)
    Path(SILVER_CURATED_DIR).mkdir(parents=True, exist_ok=True)
    Path(SILVER_ERROR_DIR).mkdir(parents=True, exist_ok=True)
    Path(GOLD_DIR).mkdir(parents=True, exist_ok=True)
    Path(MONITORING_DIR).mkdir(parents=True, exist_ok=True)
    logger.info("Checking and Creation the required directories is done")


def append_jsonl(file_path: str, record: dict) -> None:
    logger.info("Append the records to jsonl file...")
    with open(file_path, "a", encoding="utf-8") as file:
        file.write(json.dumps(record) + "\n")


def write_parquet(file_path: str, records: list[dict]) -> None:
    if not records:
        return
    df = pd.DataFrame(records)
    print(df)
    df.to_parquet(file_path, index=False)


def write_csv(file_path: str, records: list[dict]) -> None:
    if not records:
        return
    df = pd.DataFrame(records)
    df.to_csv(file_path, index=False)