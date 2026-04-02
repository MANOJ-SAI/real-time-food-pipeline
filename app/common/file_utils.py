import json
from pathlib import Path

import pandas as pd

from app.common.logger import get_logger

# How to write the files
# Reusable generic file operations used by multiple modules (generic file I/O helpers)
logger = get_logger("File Utils")

# check the directory is available or not
def ensure_parent_dir(file_path: Path) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)


def append_jsonl(file_path: Path, record: dict) -> None:
    ensure_parent_dir(file_path)

    with open(file_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

    logger.info(f"Wrote JSONL record to {file_path}")


# resetting the files
def reset_output_files(file_paths: list[Path]) -> None:
    for file_path in file_paths:
        ensure_parent_dir(file_path)
        file_path.write_text("", encoding="utf-8")
        logger.info(f"Reset file: {file_path}")


# JSONL -> DataFrame conversion
def jsonl_to_dataframe(file_path: Path) -> pd.DataFrame:
    ensure_parent_dir(file_path)

    if not file_path.exists() and file_path.stat().st_size == 0:
        logger.warning(f"JSONL file empty or missing: {file_path}")
        return pd.DataFrame()

    records = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))

    df = pd.DataFrame(records)
    logger.info(f"Loaded {len(df)} rows from JSONL {file_path}")
    return df


# JSONL -> DataFrame conversion
def write_dataframe_csv_parquet(df: pd.DataFrame, csv_path: Path, parquet_path: Path) -> None:
    ensure_parent_dir(csv_path)
    ensure_parent_dir(parquet_path)
    if "raw_event" in df.columns:
        df["raw_event"] = df["raw_event"].astype(str)
    df.to_csv(csv_path, index=False)
    df.to_parquet(parquet_path, index=False)

    logger.info(f"Wrote CSV: {csv_path}")
    logger.info(f"Wrote Parquet: {parquet_path}")
