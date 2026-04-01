from datetime import datetime

import pandas as pd
import requests

from app.common.constants import GOLD_DIR
from app.common.logger import get_logger
from app.local_simulator.local_pubsub import LocalPubSub
from app.local_simulator.local_storage import write_parquet, write_csv, ensure_directories
from app.processor.main import process_event
from app.processor.writer import write_silver_curated, write_silver_error

logger = get_logger("run_pipeline")


def build_gold_kpis(curated_records: list[dict]) -> None:
    logger.info("building the gold layer KPIs..")
    if not curated_records:
        return

    df = pd.DataFrame(curated_records)

    summary = {
        "total_events": len(df),
        "compliant_count": int((df["compliance_status"] == "COMPLIANT").sum()),
        "non_compliant_count": int((df["compliance_status"] == "NON_COMPLIANT").sum()),
        "avg_deviation_pct": round(df["deviation_pct"].mean(), 2),
        "total_calories": round(df["calories"].mean(), 2),
        "total_protein": round(df["protein"].mean(), 2)
    }

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = f"{GOLD_DIR}/gold_kpi_{timestamp}.csv"
    parquet_path = f"{GOLD_DIR}/gold_kpi_{timestamp}.parquet"

    logger.info("Writing the build_gold_kpis records in csv file..")
    write_csv(csv_path, [summary])
    logger.info("Writing the build_gold_kpis records in parquet file..")
    write_parquet(parquet_path, [summary])
    logger.info("Writing build_gold_kpis records into files successfully!!")


def run_pipeline() -> None:
    ensure_directories()
    queue = LocalPubSub()

    response = requests.get("http://127.0.0.1:8080/generate", timeout=30)
    response.raise_for_status()
    events = response.json()

    logger.info("publishing the events")
    for event in events:
        queue.publish(event)

    curated_records = []
    error_records = []

    while queue.size() > 0:
        event = queue.pull()
        processed_record, is_curated = process_event(event)

        if is_curated:
            curated_records.append(processed_record)
            logger.info(f"number of records: {len(curated_records)}")
        else:
            error_records.append(processed_record)
            logger.warning("getting error records")

    logger.info("Writing the curated records in parquet file..")
    write_silver_curated(curated_records)
    write_silver_error(error_records)

    build_gold_kpis(curated_records)

    logger.info(f"Pipeline completed. Curated: {len(curated_records)}, Errors: {len(error_records)}")


if __name__ == "__main__":
    run_pipeline()
